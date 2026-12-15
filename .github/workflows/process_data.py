"""Export the SGB collection from the DaSCH DSP-API for the Jekyll site.

The script reads all public resources of the SGB project anonymously. It writes
the CollectionBuilder metadata to `_data/sgb-metadata-csv.csv` and
`_data/sgb-metadata-json.json`. The site links IIIF derivatives and original
files on DaSCH directly. DaSCH makes no previews of PDFs, so the export renders
the first page of each public PDF to `objects/thumbs/`. Any API error or
inconsistent data stops the export, so a deploy never publishes partial data.
A failed PDF thumbnail only logs a warning: the record keeps the PDF icon.
"""

import json
import logging
import os
import re
import shutil
import tempfile
import time
import unicodedata
import xml.etree.ElementTree as ET
from collections.abc import Callable
from pathlib import Path, PurePosixPath
from typing import Any, TypeAlias
from urllib.parse import quote

import httpx2
import pandas as pd
import pypdfium2 as pdfium

JsonObject: TypeAlias = dict[str, Any]
Record: TypeAlias = dict[str, Any]

# Configuration. All values are public; the export needs no credentials.
DSP_API_URL = os.getenv("DSP_API_URL", "https://api.dasch.swiss").rstrip("/")
DSP_PROJECT_SHORTCODE = os.getenv("DSP_PROJECT_SHORTCODE", "0856")
DSP_ONTOLOGY_NAME = os.getenv("DSP_ONTOLOGY_NAME", "SGB")
DSP_INGEST_URL = os.getenv("DSP_INGEST_URL", "https://ingest.dasch.swiss").rstrip("/")
CSV_PATH = os.getenv("CSV_PATH", "_data/sgb-metadata-csv.csv")
JSON_PATH = os.getenv("JSON_PATH", "_data/sgb-metadata-json.json")
THUMBS_DIR = os.getenv("THUMBS_DIR", "objects/thumbs")
SITE_URL = os.getenv("SITE_URL", "https://forschung.stadtgeschichtebasel.ch").rstrip(
    "/"
)
MANIFESTS_DIR = os.getenv("MANIFESTS_DIR", "objects/manifests").strip("/")
ARK_PREFIX = f"https://ark.dasch.swiss/ark:/72163/1/{DSP_PROJECT_SHORTCODE}/"
PDF_THUMB_SIZE = 800

PARENT_CLASS = "Parent"
CHILD_CLASSES = ("Image", "Document", "Text", "ResourceWithoutMedia")
FILE_VALUE_PROPERTIES = (
    "knora-api:hasStillImageFileValue",
    "knora-api:hasDocumentFileValue",
    "knora-api:hasTextFileValue",
)
COLUMNS = (
    "objectid",
    "parentid",
    "title",
    "description",
    "coverage",
    "isPartOf",
    "creator",
    "publisher",
    "source",
    "date",
    "type",
    "format",
    "extent",
    "language",
    "relation",
    "rights",
    "license",
    "display_template",
    "object_location",
    "image_small",
    "image_thumb",
    "image_alt_text",
    "ark",
    "ark_version",
    "iiif_manifest",
)
# Manifest metadata: record field and German label, as in _data/config-metadata.csv.
MANIFEST_METADATA = (
    ("objectid", "Identifikator"),
    ("ark", "ARK"),
    ("creator", "Ersteller*in"),
    ("date", "Datum"),
    ("coverage", "Epoche"),
    ("isPartOf", "Gehört zu"),
    ("source", "Quelle"),
    ("publisher", "Verantwortliche Gedächtnisinstitution"),
    ("type", "Typ"),
    ("language", "Sprache"),
)
LICENSE_URI = re.compile(
    r"http://creativecommons\.org/(licenses/[a-z-]+/[0-9.]+|publicdomain/(mark|zero)/1\.0)/"
    r"|http://rightsstatements\.org/vocab/[A-Za-z-]+/1\.0/"
)
PROVIDER_URL = "https://stadtgeschichtebasel.ch/"
PLACEHOLDER_IMAGE_PATHS = {
    "assets/img/no-image.svg",
    "assets/img/placeholder.svg",
}
GEODATA_ICON = "assets/lib/icons/sgb-globe.svg"
TABLE_ICON = "assets/lib/icons/table.svg"
NO_FILE_IMAGE = "assets/img/placeholder.svg"
THUMB_SIZE = "!300,300"
SMALL_SIZE = "!1200,1200"
# DSP permission codes, weakest first.
PERMISSION_LEVELS = {"RV": 1, "V": 2, "M": 3, "D": 4, "CR": 5}
ANONYMOUS_GROUP = "knora-admin:UnknownUser"
MAX_TRIES = 3

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logging.getLogger("httpx2").setLevel(logging.WARNING)
logging.getLogger("httpx").setLevel(logging.WARNING)


# --- Retrieval ---
def get_json(
    client: httpx2.Client,
    path: str,
    params: dict[str, str | int] | None = None,
    headers: dict[str, str] | None = None,
) -> JsonObject:
    """Returns the JSON body of a GET request. Retries transient failures."""
    url = f"{DSP_API_URL}{path}"
    for attempt in range(1, MAX_TRIES + 1):
        try:
            response = client.get(url, params=params, headers=headers, timeout=60)
            response.raise_for_status()
            return response.json()
        except (httpx2.HTTPError, ValueError) as error:
            if attempt == MAX_TRIES:
                raise RuntimeError(f"GET {url} failed: {error}") from error
            logging.warning("GET %s failed (try %d): %s", url, attempt, error)
            time.sleep(2**attempt)
    raise AssertionError("unreachable")


def resolve_project(client: httpx2.Client) -> tuple[str, str]:
    """Returns the project IRI and the IRI of the configured ontology."""
    project = get_json(client, f"/admin/projects/shortcode/{DSP_PROJECT_SHORTCODE}")[
        "project"
    ]
    suffix = f"/{DSP_ONTOLOGY_NAME}/v2"
    ontologies = [iri for iri in project["ontologies"] if iri.endswith(suffix)]
    if len(ontologies) != 1:
        raise ValueError(f"Ontology {DSP_ONTOLOGY_NAME} not found in project")
    return project["id"], ontologies[0]


def fetch_class(
    client: httpx2.Client, class_iri: str, project_iri: str
) -> list[JsonObject]:
    """Returns all resources of a class. Follows `mayHaveMoreResults`."""
    resources: list[JsonObject] = []
    page = 0
    while True:
        body = get_json(
            client,
            "/v2/resources",
            params={"resourceClass": class_iri, "page": page},
            headers={"X-Knora-Accept-Project": project_iri},
        )
        if "@graph" in body:
            resources.extend(body["@graph"])
        elif "@id" in body:
            resources.append(body)
        if not body.get("knora-api:mayHaveMoreResults"):
            return resources
        page += 1


def fetch_list_labels(client: httpx2.Client, project_iri: str) -> dict[str, str]:
    """Returns the label of every list node of the project, by node IRI."""
    labels: dict[str, str] = {}
    lists = get_json(client, "/admin/lists", params={"projectIri": project_iri})
    for list_info in lists["lists"]:
        root = get_json(client, f"/v2/lists/{quote(list_info['id'], safe='')}")
        labels.update(collect_list_labels(root))
    return labels


def collect_list_labels(node: JsonObject) -> dict[str, str]:
    """Indexes the labels of all sub-nodes of a list node, recursively."""
    labels: dict[str, str] = {}
    for child in as_list(node.get("knora-api:hasSubListNode")):
        labels[child["@id"]] = label_text(child.get("rdfs:label"))
        labels.update(collect_list_labels(child))
    return labels


def label_text(label: object) -> str:
    """Returns a plain label. Prefers German, then English, for tagged labels."""
    if isinstance(label, str):
        return label
    tagged = {
        item.get("@language"): item.get("@value", "")
        for item in as_list(label)
        if isinstance(item, dict)
    }
    return tagged.get("de") or tagged.get("en") or next(iter(tagged.values()), "")


# --- Value parsing ---
def as_list(value: object) -> list[Any]:
    """Returns a JSON-LD value as a list. DSP sends one value as an object."""
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def values(resource: JsonObject, prop: str) -> list[JsonObject]:
    """Returns the values of an ontology property of a resource."""
    return as_list(resource.get(f"{DSP_ONTOLOGY_NAME}:{prop}"))


def standoff_to_markdown(xml: str) -> str:
    """Converts DSP standard-mapping XML to text. Links become Markdown links."""

    def render(element: ET.Element) -> str:
        inner = (element.text or "") + "".join(
            render(child) + (child.tail or "") for child in element
        )
        if element.tag == "a" and element.get("href"):
            return f"[{inner}]({element.get('href')})"
        if element.tag == "br":
            return "\n"
        if element.tag == "p":
            return inner + "\n"
        return inner

    return render(ET.fromstring(xml)).strip()


def text_value(value: JsonObject) -> str:
    """Returns the text of a DSP text value, plain or formatted."""
    if "knora-api:textValueAsXml" in value:
        return standoff_to_markdown(value["knora-api:textValueAsXml"])
    return str(value.get("knora-api:valueAsString", "")).strip()


def first_text(resource: JsonObject, prop: str) -> str:
    """Returns the first text value of a property, or an empty string."""
    texts = [text_value(value) for value in values(resource, prop)]
    return next((text for text in texts if text), "")


def multi_text(resource: JsonObject, prop: str) -> list[str]:
    """Returns all text values of a property. Escapes the CSV separator `;`.

    Plain texts come before links, as in the former Omeka export.
    """
    texts = [text_value(value) for value in values(resource, prop)]
    texts = sorted((text for text in texts if text), key=is_markdown_link)
    return [text.replace(";", "&#59") for text in texts]


def is_markdown_link(text: str) -> bool:
    """Returns whether a text is one Markdown link."""
    return bool(re.fullmatch(r"\[[^\]]*\]\(\S*\)", text))


def list_label(resource: JsonObject, prop: str, labels: dict[str, str]) -> str:
    """Returns the label of the first list value of a property."""
    for value in values(resource, prop):
        node = value.get("knora-api:listValueAsListNode", {})
        node_iri = node.get("@id") if isinstance(node, dict) else node
        if node_iri not in labels:
            raise ValueError(f"Unknown list node {node_iri}")
        return labels[node_iri]
    return ""


def link_target(resource: JsonObject) -> str:
    """Returns the IRI of the parent that a child links to, or an empty string."""
    for value in values(resource, "linkToParentObjectValue"):
        target = value.get("knora-api:linkValueHasTarget") or value.get(
            "knora-api:linkValueHasTargetIri"
        )
        if isinstance(target, dict) and target.get("@id"):
            return target["@id"]
    return ""


def anonymous_level(permissions: object) -> int:
    """Returns the permission level of anonymous users, 0 if they have none."""
    if not isinstance(permissions, str):
        return 0
    level = 0
    for grant in permissions.split("|"):
        code, _, groups = grant.strip().partition(" ")
        if ANONYMOUS_GROUP in groups.split(","):
            level = max(level, PERMISSION_LEVELS.get(code, 0))
    return level


def file_value(resource: JsonObject) -> JsonObject | None:
    """Returns the file value of a resource, if it has one."""
    for prop in FILE_VALUE_PROPERTIES:
        found = as_list(resource.get(prop))
        if found:
            return found[0]
    return None


def iiif_base(value: JsonObject) -> str:
    """Returns the IIIF image URL without region and size parts."""
    url = value.get("knora-api:fileValueAsUrl", {})
    url = url.get("@value", "") if isinstance(url, dict) else str(url)
    base = url.split("/full/", 1)[0]
    return re.sub(r"^(https://[^/:]+):443/", r"\1/", base)


def ark_urls(resource: JsonObject) -> tuple[str, str]:
    """Returns the ARK and the version ARK of a resource, as the API sends them.

    Never builds an ARK: the check character comes from DaSCH.
    """

    def read(prop: str) -> str:
        value = resource.get(prop, "")
        return str(value.get("@value", "") if isinstance(value, dict) else value)

    ark, version = read("knora-api:arkUrl"), read("knora-api:versionArkUrl")
    if not ark.startswith(ARK_PREFIX):
        raise ValueError(f"{resource.get('@id')} has no valid ARK: {ark!r}")
    if version and not version.startswith(f"{ark}."):
        raise ValueError(f"{resource.get('@id')} has a mismatching version ARK")
    return ark, version


def viewable_image(resource: JsonObject) -> tuple[str, int, int] | None:
    """Returns the IIIF service id, width and height of a public image, or None.

    Images with only `RV` get no canvas: their served size can be smaller.
    """
    found = as_list(resource.get("knora-api:hasStillImageFileValue"))
    if not found:
        return None
    value = found[0]
    if anonymous_level(value.get("knora-api:hasPermissions")) < PERMISSION_LEVELS["V"]:
        return None
    width = int(value.get("knora-api:stillImageFileValueHasDimX") or 0)
    height = int(value.get("knora-api:stillImageFileValueHasDimY") or 0)
    if not width or not height:
        logging.warning("%s: image has no dimensions", resource.get("@id"))
        return None
    return iiif_base(value), width, height


def iiif_size(value: JsonObject, limit: str) -> str:
    """Returns a IIIF size that fits `limit` and never upscales.

    The server answers 400 when `!N,N` is larger than the original. The size `max`
    gives the original then. Without known dimensions, the size stays `limit`.
    """
    size = int(limit.split(",")[1])
    longest = max(
        (
            int(value.get(key) or 0)
            for key in (
                "knora-api:stillImageFileValueHasDimX",
                "knora-api:stillImageFileValueHasDimY",
            )
        ),
        default=0,
    )
    return limit if not longest or longest >= size else "max"


def file_urls(resource: JsonObject, format_value: str) -> tuple[str, str, str]:
    """Returns the original URL, the small image and the thumbnail of a resource.

    Files that anonymous users may not see get no URL (fail closed).
    """
    value = file_value(resource)
    is_image_class = "knora-api:hasStillImageFileValue" in resource
    if value is None:
        placeholder = NO_FILE_IMAGE if resource["@type"].endswith(":Image") else ""
        return "", placeholder, placeholder

    level = anonymous_level(value.get("knora-api:hasPermissions"))
    original = ""
    if level >= PERMISSION_LEVELS["V"]:
        asset_id = PurePosixPath(value["knora-api:fileValueHasFilename"]).stem
        original = (
            f"{DSP_INGEST_URL}/projects/{DSP_PROJECT_SHORTCODE}"
            f"/assets/{asset_id}/original"
        )

    fmt = format_value.lower()
    if "geo+json" in fmt:
        return original, GEODATA_ICON, GEODATA_ICON
    if fmt == "text/csv":
        return original, TABLE_ICON, TABLE_ICON
    if is_image_class:
        if level < PERMISSION_LEVELS["RV"]:
            return original, NO_FILE_IMAGE, NO_FILE_IMAGE
        base = iiif_base(value)
        return (
            original,
            f"{base}/full/{iiif_size(value, SMALL_SIZE)}/0/default.jpg",
            f"{base}/full/{iiif_size(value, THUMB_SIZE)}/0/default.jpg",
        )
    return original, "", ""


# --- PDF thumbnails ---
def pdf_thumbnail(client: httpx2.Client, record: Record, directory: str) -> str:
    """Renders page 1 of a public PDF to a JPEG and returns its site path.

    The file name is the DaSCH asset ID, so a cached file is used again until
    the PDF changes. Returns an empty string on any failure.
    """
    url = record.get("object_location", "")
    if not url:
        return ""
    asset_id = url.rstrip("/").split("/")[-2]
    path = Path(directory) / f"{asset_id}.jpg"
    if path.exists():
        return path.as_posix()
    try:
        response = client.get(url, timeout=120, follow_redirects=True)
        response.raise_for_status()
        pdf = pdfium.PdfDocument(response.content)
        page = pdf[0]
        scale = PDF_THUMB_SIZE / max(page.get_size())
        image = page.render(scale=scale).to_pil().convert("RGB")
        path.parent.mkdir(parents=True, exist_ok=True)
        image.save(path, "JPEG", quality=80)
        pdf.close()
    except Exception as error:  # noqa: BLE001 - a thumbnail is cosmetic
        logging.warning("No thumbnail for %s: %s", record.get("objectid"), error)
        return ""
    return path.as_posix()


def prune_thumbnails(records: list[Record], directory: str) -> None:
    """Deletes cached thumbnails that no record uses, e.g. of withdrawn PDFs."""
    used = {Path(r["image_thumb"]).name for r in records if r.get("image_thumb")}
    for path in Path(directory).glob("*.jpg"):
        if path.name not in used:
            path.unlink()


# --- Records ---
def identifier(resource: JsonObject) -> str:
    """Returns the single SGB identifier of a resource. Rejects missing ones."""
    found = [text_value(value) for value in values(resource, "hasIdentifier")]
    found = [text for text in found if text]
    if len(found) != 1:
        raise ValueError(f"{resource.get('@id')} has {len(found)} identifiers")
    return found[0]


def infer_display_template(format_value: str) -> str:
    """Infers the display template type based on the format value."""
    if "image" in format_value.lower():
        return "image"
    elif "pdf" in format_value.lower():
        return "pdf"
    elif "geo+json" in format_value.lower():
        return "geodata"
    else:
        return "record"


def resource_to_record(
    resource: JsonObject, labels: dict[str, str], parentid: str = ""
) -> Record:
    """Maps a DSP resource to a CollectionBuilder record."""
    ark, ark_version = ark_urls(resource)
    format_value = list_label(resource, "hasFormatList", labels)
    if parentid:
        display_template = infer_display_template(format_value)
        object_location, image_small, image_thumb = file_urls(resource, format_value)
    else:
        display_template = "compound_object"
        object_location, image_small, image_thumb = "", "", ""
    record = {
        "objectid": identifier(resource),
        "parentid": parentid,
        "title": first_text(resource, "hasTitle"),
        "description": first_text(resource, "hasDescription"),
        "coverage": list_label(resource, "hasTemporalList", labels),
        "isPartOf": multi_text(resource, "isPartOf"),
        "creator": multi_text(resource, "hasCreator"),
        "publisher": multi_text(resource, "hasPublisher"),
        "source": multi_text(resource, "hasSource"),
        "date": first_text(resource, "hasDate"),
        "type": list_label(resource, "hasTypeList", labels).title(),
        "format": format_value,
        "extent": first_text(resource, "hasExtent"),
        "language": list_label(resource, "hasLanguageList", labels),
        "relation": multi_text(resource, "hasRelation"),
        "rights": first_text(resource, "hasRights"),
        "license": list_label(resource, "hasLicenseList", labels),
        "display_template": display_template,
        "object_location": object_location,
        "image_small": image_small,
        "image_thumb": image_thumb,
        "image_alt_text": first_text(resource, "hasAbstract"),
        "ark": ark,
        "ark_version": ark_version,
        "iiif_manifest": "",
    }
    return {column: record[column] for column in COLUMNS}


SAFE_LINK_SCHEMES = ("http", "https", "mailto")


def is_safe_link(url: str) -> bool:
    """Returns whether a link URL is relative, an anchor, or http, https or mailto."""
    if re.search(r"[\x00-\x20\x7f]", url):
        return False
    scheme = re.match(r"([^:/?#]*):", url)
    return scheme is None or scheme.group(1).lower() in SAFE_LINK_SCHEMES


def link_to_anchor(match: re.Match[str]) -> str:
    """Returns an `<a>` for a Markdown link, or only its text for an unsafe URL."""
    text, url = match.group(1), match.group(2)
    # The URL is already escaped. `&` only starts the entities this function writes.
    if not is_safe_link(url.replace("&amp;", "&")):
        return text
    return f'<a href="{url}">{text}</a>'


def html_value(text: str) -> str:
    """Returns text for a IIIF value: escaped, with Markdown links as `<a>`.

    IIIF reads a value as HTML only if it is well-formed XML that starts with `<`.
    Thus a value with markup gets one `<span>`, and line breaks are `<br/>`.
    """
    text = text.replace("&#59", ";")
    escaped = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    escaped = escaped.replace('"', "&quot;")
    # Link text may hold one level of brackets, the URL one level of parentheses.
    link = r"\[((?:[^\[\]]|\[[^\]]*\])*)\]\(((?:[^()\s]|\([^()\s]*\))*)\)"
    html = re.sub(link, link_to_anchor, escaped).replace("\n", "<br/>")
    return f"<span>{html}</span>" if html != text else html


def join_values(parts: list[str]) -> str:
    """Joins IIIF HTML values with line breaks."""
    if len(parts) == 1:
        return parts[0]
    inner = "<br/>".join(
        re.sub(r"^<span>(.*)</span>$", r"\1", p, flags=re.S) for p in parts
    )
    return f"<span>{inner}</span>"


def iiif_metadata(record: Record) -> list[JsonObject]:
    """Returns the manifest metadata entries of a record, without empty fields."""
    entries = []
    for key, label in MANIFEST_METADATA:
        value = record.get(key)
        parts = value if isinstance(value, list) else [value]
        parts = [html_value(str(part)) for part in parts if part]
        if key == "ark" and parts:
            parts = [f'<span><a href="{record[key]}">{record[key]}</a></span>']
        if parts:
            entries.append(
                {"label": {"de": [label]}, "value": {"de": [join_values(parts)]}}
            )
    return entries


def iiif_rights(licenses: set[str]) -> str:
    """Returns one valid license URI for the manifest, or an empty string."""
    if len(licenses) != 1:
        return ""
    uri = next(iter(licenses)).replace(
        "https://creativecommons.org/", "http://creativecommons.org/"
    )
    return uri if LICENSE_URI.fullmatch(uri) else ""


def build_manifest(
    parent: Record, images: list[tuple[Record, str, int, int]]
) -> JsonObject | None:
    """Returns a IIIF Presentation 3.0 manifest, or None without images.

    `images` holds child record, service id, width and height, in display order.
    """
    if not images:
        return None
    base = f"{SITE_URL}/{MANIFESTS_DIR}"
    manifest_id = f"{base}/{parent['objectid']}.json"
    canvases = []
    for child, service, width, height in images:
        canvas_id = f"{base}/{parent['objectid']}/canvas/{child['objectid']}"
        canvas: JsonObject = {
            "id": canvas_id,
            "type": "Canvas",
            "label": {"de": [child["title"] or child["objectid"]]},
            "width": width,
            "height": height,
            "metadata": iiif_metadata(child),
            "items": [
                {
                    "id": f"{canvas_id}/page",
                    "type": "AnnotationPage",
                    "items": [
                        {
                            "id": f"{canvas_id}/page/image",
                            "type": "Annotation",
                            "motivation": "painting",
                            "target": canvas_id,
                            "body": {
                                "id": f"{service}/full/max/0/default.jpg",
                                "type": "Image",
                                "format": "image/jpeg",
                                "width": width,
                                "height": height,
                                "service": [
                                    {
                                        "id": service,
                                        "type": "ImageService3",
                                        "profile": "level2",
                                    }
                                ],
                            },
                        }
                    ],
                }
            ],
        }
        if rights := iiif_rights({child["license"]}):
            canvas["rights"] = rights
        canvases.append(canvas)

    manifest: JsonObject = {
        "@context": "http://iiif.io/api/presentation/3/context.json",
        "id": manifest_id,
        "type": "Manifest",
        "label": {"de": [parent["title"] or parent["objectid"]]},
    }
    if parent["description"]:
        manifest["summary"] = {"de": [html_value(parent["description"])]}
    manifest["metadata"] = iiif_metadata(parent)
    rights_texts = list(dict.fromkeys(c["rights"] for c, *_ in images if c["rights"]))
    if rights_texts:
        manifest["requiredStatement"] = {
            "label": {"de": ["Rechte"]},
            "value": {"de": [join_values([html_value(t) for t in rights_texts])]},
        }
    if rights := iiif_rights({c["license"] for c, *_ in images}):
        manifest["rights"] = rights
    manifest["homepage"] = [
        {
            "id": f"{SITE_URL}/items/{parent['objectid']}.html",
            "type": "Text",
            "label": {"de": ["Forschungsdatenplattform Stadt.Geschichte.Basel"]},
            "format": "text/html",
        }
    ]
    if images[0][0]["image_thumb"]:
        manifest["thumbnail"] = [
            {"id": images[0][0]["image_thumb"], "type": "Image", "format": "image/jpeg"}
        ]
    manifest["provider"] = [
        {
            "id": PROVIDER_URL,
            "type": "Agent",
            "label": {"de": ["Stadt.Geschichte.Basel"]},
            "homepage": [
                {
                    "id": PROVIDER_URL,
                    "type": "Text",
                    "label": {"de": ["Stadt.Geschichte.Basel"]},
                    "format": "text/html",
                }
            ],
        }
    ]
    manifest["items"] = canvases
    return manifest


def save_manifests(
    manifests: dict[str, JsonObject],
    directory: str,
    protected: tuple[str, ...] = (THUMBS_DIR,),
) -> None:
    """Replaces the manifest files in a directory. Stops on a write error.

    Writes to a unique staging directory first, so a failure keeps the old files.
    Deletes only `*.json` files in the target. Rejects a target that is, or holds,
    another output folder.
    """
    path = Path(directory).resolve()
    for other in protected:
        other_path = Path(other).resolve()
        if path == other_path or path in other_path.parents or path == Path.cwd():
            raise ValueError(f"MANIFESTS_DIR {directory} overlaps {other}")
    path.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=".manifests-", dir=path.parent))
    try:
        for objectid, manifest in manifests.items():
            (staging / f"{objectid}.json").write_text(
                json.dumps(manifest, ensure_ascii=False), encoding="utf-8"
            )
        for old in path.glob("*.json"):
            old.unlink()
        for new in staging.iterdir():
            new.replace(path / new.name)
    finally:
        shutil.rmtree(staging, ignore_errors=True)


def natural_key(text: str) -> list[int | str]:
    """Sorts `m1_2` before `m1_10`."""
    return [int(part) if part.isdigit() else part for part in re.split(r"(\d+)", text)]


def has_meaningful_preview(image_path: object) -> bool:
    """Returns whether an image path points to a non-placeholder preview."""
    return (
        isinstance(image_path, str)
        and bool(image_path)
        and image_path not in PLACEHOLDER_IMAGE_PATHS
    )


def apply_media_preview(item_record: Record, media_records: list[Record]) -> Record:
    """Uses the first meaningful child preview for a parent item when needed."""
    if has_meaningful_preview(item_record.get("image_thumb")) or has_meaningful_preview(
        item_record.get("image_small")
    ):
        return item_record

    def find_first_valid_preview_record(records: list[Record]) -> Record | None:
        for media_record in records:
            media_preview = media_record.get("image_thumb") or media_record.get(
                "image_small"
            )
            if has_meaningful_preview(media_preview):
                return media_record
        return None

    image_media_records = []
    for media_record in media_records:
        format_value = media_record.get("format", "")
        format_text = format_value if isinstance(format_value, str) else ""
        if media_record.get(
            "display_template"
        ) == "image" or format_text.lower().startswith("image/"):
            image_media_records.append(media_record)

    preview_record = find_first_valid_preview_record(
        image_media_records
    ) or find_first_valid_preview_record(media_records)
    if not preview_record:
        return item_record

    item_record["image_thumb"] = preview_record.get(
        "image_thumb"
    ) or preview_record.get("image_small")
    item_record["image_small"] = preview_record.get(
        "image_small"
    ) or preview_record.get("image_thumb")
    if preview_record.get("image_alt_text"):
        item_record["image_alt_text"] = preview_record["image_alt_text"]

    return item_record


def build_records(
    parents: list[JsonObject],
    children: list[JsonObject],
    labels: dict[str, str],
    pdf_thumb: Callable[[Record], str] | None = None,
) -> tuple[list[Record], dict[str, JsonObject]]:
    """Returns the records and the IIIF manifests, by parent identifier.

    The records list each parent, followed by the records of its children.

    `pdf_thumb` returns a preview path for a PDF record, or an empty string.
    Rejects duplicate identifiers and children without a known parent.
    """
    if not parents:
        raise ValueError("No parent resources received")
    parent_ids = {resource["@id"]: identifier(resource) for resource in parents}
    child_records: dict[str, list[tuple[Record, tuple[str, int, int] | None]]] = {
        pid: [] for pid in parent_ids.values()
    }
    for resource in children:
        target = link_target(resource)
        if target not in parent_ids:
            raise ValueError(f"{resource.get('@id')} has no known parent: {target!r}")
        parentid = parent_ids[target]
        record = resource_to_record(resource, labels, parentid)
        if pdf_thumb and record["display_template"] == "pdf":
            thumb = pdf_thumb(record)
            if thumb:
                record["image_thumb"] = record["image_small"] = thumb
        child_records[parentid].append((record, viewable_image(resource)))

    records: list[Record] = []
    manifests: dict[str, JsonObject] = {}
    for resource in sorted(parents, key=lambda r: natural_key(parent_ids[r["@id"]])):
        parent = resource_to_record(resource, labels)
        pairs = sorted(
            child_records[parent["objectid"]],
            key=lambda pair: natural_key(pair[0]["objectid"]),
        )
        kids = [kid for kid, _ in pairs]
        images = [(kid, *image) for kid, image in pairs if image]
        manifest = build_manifest(parent, images)
        if manifest:
            parent["iiif_manifest"] = manifest["id"]
            manifests[parent["objectid"]] = manifest
        records.append(apply_media_preview(parent, kids))
        records.extend(kids)

    seen: set[str] = set()
    duplicates = {
        r["objectid"]
        for r in records
        if r["objectid"] in seen or seen.add(r["objectid"])
    }
    if duplicates:
        raise ValueError(f"Duplicate identifiers: {sorted(duplicates)}")
    return records, manifests


def normalize_record(record: Record) -> Record:
    """Normalizes all string fields in a record to Unicode NFC form."""
    return {
        key: unicodedata.normalize("NFC", value) if isinstance(value, str) else value
        for key, value in record.items()
    }


# --- Main Processing Function ---
def main() -> None:
    with httpx2.Client() as client:
        project_iri, ontology_iri = resolve_project(client)
        logging.info("Reading project %s from %s", project_iri, DSP_API_URL)
        labels = fetch_list_labels(client, project_iri)
        resources: dict[str, list[JsonObject]] = {}
        for class_name in (PARENT_CLASS, *CHILD_CLASSES):
            resources[class_name] = fetch_class(
                client, f"{ontology_iri}#{class_name}", project_iri
            )
            logging.info("%s: %d resources", class_name, len(resources[class_name]))
            if not resources[class_name]:
                raise ValueError(f"No {class_name} resources received")

        children = [r for name in CHILD_CLASSES for r in resources[name]]
        records, manifests = build_records(
            resources[PARENT_CLASS],
            children,
            labels,
            lambda record: pdf_thumbnail(client, record, THUMBS_DIR),
        )
    prune_thumbnails(records, THUMBS_DIR)
    save_manifests(manifests, MANIFESTS_DIR)
    save_to_files([normalize_record(record) for record in records], CSV_PATH, JSON_PATH)


def save_to_files(records: list[Record], csv_path: str, json_path: str) -> None:
    """Saves data to both CSV and JSON files."""
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False)
    logging.info(f"JSON file has been saved to {json_path}")

    # Convert list of records to a DataFrame and save as CSV
    records = [
        {
            key: ";".join(value) if isinstance(value, list) else value
            for key, value in record.items()
        }
        for record in records
    ]
    df = pd.DataFrame(records, columns=list(COLUMNS))
    df.to_csv(csv_path, index=False)
    logging.info(f"CSV file has been saved to {csv_path}")


if __name__ == "__main__":
    main()
