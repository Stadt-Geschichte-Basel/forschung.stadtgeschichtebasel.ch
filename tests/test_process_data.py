"""Tests for the DaSCH export in process_data.py.

The fixtures under tests/fixtures/ hold real, trimmed DSP-API responses of the
SGB project (shortcode 0856). The tests use no network.
"""

import csv
import io
import json
import sys
from pathlib import Path
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".github" / "workflows"))

import process_data as p  # noqa: E402

FIXTURES = Path(__file__).parent / "fixtures"
RESOURCES: list[dict[str, Any]] = json.loads(
    (FIXTURES / "dsp_resources.json").read_text(encoding="utf-8")
)
LABELS: dict[str, str] = json.loads(
    (FIXTURES / "dsp_list_labels.json").read_text(encoding="utf-8")
)
PUBLIC = "CR knora-admin:ProjectAdmin|D knora-admin:ProjectMember|V knora-admin:KnownUser,knora-admin:UnknownUser"


def resource(objectid: str) -> dict[str, Any]:
    return next(r for r in RESOURCES if p.identifier(r) == objectid)


def text(value: str) -> dict[str, str]:
    return {"@type": "knora-api:TextValue", "knora-api:valueAsString": value}


def xml(body: str) -> dict[str, str]:
    return {
        "@type": "knora-api:TextValue",
        "knora-api:textValueAsXml": f'<?xml version="1.0" encoding="UTF-8"?>\n<text>{body}</text>',
    }


# --- Value parsing ---
def test_as_list_normalizes_singletons() -> None:
    assert p.as_list(None) == []
    assert p.as_list({"a": 1}) == [{"a": 1}]
    assert p.as_list([1, 2]) == [1, 2]


def test_text_value_reads_plain_text() -> None:
    assert p.text_value(text(" abb1 ")) == "abb1"


def test_standoff_link_becomes_markdown() -> None:
    value = xml('<a href="https://doi.org/x">Die Stadt; 1856 &amp; 1914</a>')
    assert p.text_value(value) == "[Die Stadt; 1856 & 1914](https://doi.org/x)"


def test_standoff_mixed_text_keeps_order_and_breaks() -> None:
    value = xml('<p>Siehe <a href="https://a.ch">A</a> und B.</p><p>Zwei<br/>Drei</p>')
    assert p.text_value(value) == "Siehe [A](https://a.ch) und B.\nZwei\nDrei"


def test_multi_text_escapes_semicolons_and_puts_links_last() -> None:
    res = {"SGB:hasSource": [xml('<a href="https://x.ch">L</a>'), text("a; b")]}
    assert p.multi_text(res, "hasSource") == ["a&#59 b", "[L](https://x.ch)"]


def test_multi_text_orders_real_values_like_omeka() -> None:
    sources = p.multi_text(resource("m10671_1"), "hasSource")
    assert sources[0].startswith("Jochen Sander")
    assert sources[1].startswith("[Oberried Altar (links), Wikipedia]")


def test_collect_list_labels_walks_nested_nodes() -> None:
    root = json.loads((FIXTURES / "dsp_list_temporal.json").read_text(encoding="utf-8"))
    labels = p.collect_list_labels(root)
    assert "Frühe Neuzeit" in labels.values()
    assert len(labels) == 7


def test_collect_list_labels_accepts_single_sub_node() -> None:
    root = {"knora-api:hasSubListNode": {"@id": "n1", "rdfs:label": "de"}}
    assert p.collect_list_labels(root) == {"n1": "de"}


def test_label_text_prefers_german() -> None:
    label = [
        {"@language": "en", "@value": "Era"},
        {"@language": "de", "@value": "Epoche"},
    ]
    assert p.label_text(label) == "Epoche"


def test_list_label_rejects_unknown_node() -> None:
    res = {"SGB:hasTypeList": {"knora-api:listValueAsListNode": {"@id": "x"}}}
    with pytest.raises(ValueError, match="Unknown list node"):
        p.list_label(res, "hasTypeList", {})


def test_anonymous_level() -> None:
    assert p.anonymous_level(PUBLIC) == p.PERMISSION_LEVELS["V"]
    assert p.anonymous_level("RV knora-admin:UnknownUser") == p.PERMISSION_LEVELS["RV"]
    assert p.anonymous_level("V knora-admin:KnownUser") == 0
    assert p.anonymous_level(None) == 0


# --- Files ---
def test_image_record_links_iiif_and_original() -> None:
    record = p.resource_to_record(resource("m-seide-07_1"), LABELS, "ds-seide-07")
    assert record["object_location"] == (
        "https://ingest.dasch.swiss/projects/0856/assets/0zY28RjhehL-pqAvyQz6qpv/original"
    )
    assert record["image_thumb"] == (
        "https://iiif.dasch.swiss/0856/0zY28RjhehL-pqAvyQz6qpv.jpx/full/!300,300/0/default.jpg"
    )
    assert record["image_small"].endswith("/full/!1200,1200/0/default.jpg")
    assert ":443" not in record["image_small"]
    assert record["display_template"] == "image"


def test_iiif_size_never_upscales() -> None:
    dim_x = "knora-api:stillImageFileValueHasDimX"
    dim_y = "knora-api:stillImageFileValueHasDimY"
    assert p.iiif_size({dim_x: 5467, dim_y: 8200}, p.SMALL_SIZE) == "!1200,1200"
    assert p.iiif_size({dim_x: 622, dim_y: 470}, p.SMALL_SIZE) == "max"
    assert p.iiif_size({dim_x: 622, dim_y: 470}, p.THUMB_SIZE) == "!300,300"
    assert p.iiif_size({dim_x: 200, dim_y: 100}, p.THUMB_SIZE) == "max"
    assert p.iiif_size({}, p.SMALL_SIZE) == "!1200,1200"


def test_csv_and_geojson_use_icons_and_keep_download() -> None:
    table = p.resource_to_record(resource("m76999_3"), LABELS, "abb76999")
    geo = p.resource_to_record(resource("m40589_3"), LABELS, "abb40589")
    assert (table["format"], table["image_thumb"]) == ("text/csv", p.TABLE_ICON)
    assert (geo["display_template"], geo["image_thumb"]) == ("geodata", p.GEODATA_ICON)
    assert table["object_location"].endswith("/original")
    assert geo["object_location"].endswith("/original")


def test_pdf_has_download_but_no_preview() -> None:
    record = p.resource_to_record(resource("m21535_2"), LABELS, "abb21535")
    assert record["display_template"] == "pdf"
    assert record["object_location"].endswith("/original")
    assert record["image_thumb"] == ""


def test_image_without_file_gets_placeholder() -> None:
    record = p.resource_to_record(
        resource("m-kontrollbuero-08_1"), LABELS, "ds-kontrollbuero-08"
    )
    assert record["object_location"] == ""
    assert record["image_thumb"] == p.NO_FILE_IMAGE


def test_restricted_file_gets_no_url() -> None:
    res = json.loads(json.dumps(resource("m-seide-07_1")))
    res["knora-api:hasStillImageFileValue"]["knora-api:hasPermissions"] = (
        "V knora-admin:KnownUser"
    )
    record = p.resource_to_record(res, LABELS, "ds-seide-07")
    assert record["object_location"] == ""
    assert record["image_thumb"] == p.NO_FILE_IMAGE


def test_restricted_view_gives_preview_only() -> None:
    res = json.loads(json.dumps(resource("m-seide-07_1")))
    res["knora-api:hasStillImageFileValue"]["knora-api:hasPermissions"] = (
        "RV knora-admin:UnknownUser"
    )
    record = p.resource_to_record(res, LABELS, "ds-seide-07")
    assert record["object_location"] == ""
    assert record["image_thumb"].startswith("https://iiif.dasch.swiss/")


# --- Records ---
def test_record_maps_metadata_fields() -> None:
    record = p.resource_to_record(resource("m-seide-07_1"), LABELS, "ds-seide-07")
    assert list(record) == list(p.COLUMNS)
    assert record["objectid"] == "m-seide-07_1"
    assert record["type"] == "Image"
    assert record["format"] == "image/jpeg"
    assert record["coverage"] == "19. Jahrhundert"
    assert record["language"] == "de"
    assert record["license"] == "https://creativecommons.org/publicdomain/mark/1.0/"
    assert record["date"] == "1836"
    assert record["relation"][0].startswith("[Verbriefte Märkte")


def test_parent_record_is_compound_object() -> None:
    record = p.resource_to_record(resource("abb89816"), LABELS)
    assert record["display_template"] == "compound_object"
    assert record["parentid"] == ""
    assert record["isPartOf"] == [
        "[Die beschleunigte Stadt. 1856 – 1914](https://doi.org/10.21255/sgb-06-810743)"
    ]


def split_classes() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    parents = [r for r in RESOURCES if r["@type"] == "SGB:Parent"]
    children = [r for r in RESOURCES if r["@type"] != "SGB:Parent"]
    return parents, children


def test_build_records_orders_parents_then_children_and_sets_preview() -> None:
    parents, children = split_classes()
    records, _ = p.build_records(parents, list(reversed(children)), LABELS)
    assert len(records) == len(RESOURCES)
    ids = [r["objectid"] for r in records]
    assert ids.index("ds-seide-07") + 1 == ids.index("m-seide-07_1")
    parent = records[ids.index("ds-seide-07")]
    assert parent["image_thumb"] == records[ids.index("m-seide-07_1")]["image_thumb"]
    for record in records:
        if record["parentid"]:
            assert ids.index(record["parentid"]) < ids.index(record["objectid"])


def test_natural_key_sorts_numbers() -> None:
    assert sorted(["m1_10", "m1_2"], key=p.natural_key) == ["m1_2", "m1_10"]


def test_build_records_rejects_orphan_child() -> None:
    parents, children = split_classes()
    orphan = json.loads(json.dumps(children[0]))
    del orphan["SGB:linkToParentObjectValue"]
    with pytest.raises(ValueError, match="no known parent"):
        p.build_records(parents, [orphan], LABELS)


def test_build_records_rejects_unknown_parent() -> None:
    parents, children = split_classes()
    with pytest.raises(ValueError, match="no known parent"):
        p.build_records(parents[1:2], children, LABELS)


def test_build_records_rejects_duplicate_identifier() -> None:
    parents, children = split_classes()
    copy = json.loads(json.dumps(parents[0]))
    copy["@id"] = "http://rdfh.ch/0856/copy"
    with pytest.raises(ValueError, match="Duplicate identifiers"):
        p.build_records([*parents, copy], children, LABELS)


def test_build_records_rejects_missing_identifier() -> None:
    parents, children = split_classes()
    broken = json.loads(json.dumps(parents[0]))
    del broken["SGB:hasIdentifier"]
    with pytest.raises(ValueError, match="0 identifiers"):
        p.build_records([broken], children, LABELS)


def test_build_records_rejects_empty_result() -> None:
    with pytest.raises(ValueError, match="No parent"):
        p.build_records([], [], LABELS)


def test_has_meaningful_preview() -> None:
    assert p.has_meaningful_preview("https://iiif.dasch.swiss/x.jpg")
    assert not p.has_meaningful_preview("assets/img/placeholder.svg")
    assert not p.has_meaningful_preview("")
    assert not p.has_meaningful_preview(None)


def test_apply_media_preview_prefers_image_children() -> None:
    item = {"image_thumb": "", "image_small": ""}
    media = [
        {
            "format": "text/csv",
            "image_thumb": p.TABLE_ICON,
            "image_small": p.TABLE_ICON,
        },
        {"format": "image/jpeg", "image_thumb": "t.jpg", "image_small": "s.jpg"},
    ]
    assert p.apply_media_preview(item, media)["image_thumb"] == "t.jpg"


# --- Retrieval ---
class FakeResponse:
    def __init__(self, body: dict[str, Any], status: int = 200) -> None:
        self.body = body
        self.status = status

    def raise_for_status(self) -> None:
        if self.status >= 400:
            raise p.httpx2.HTTPError(f"status {self.status}")

    def json(self) -> dict[str, Any]:
        return self.body


class FakeClient:
    def __init__(self, responses: list[FakeResponse]) -> None:
        self.responses = responses
        self.calls: list[dict[str, Any]] = []

    def get(self, url: str, **kwargs: Any) -> FakeResponse:
        self.calls.append({"url": url, **kwargs})
        return self.responses.pop(0)


def test_fetch_class_follows_more_results_through_empty_page() -> None:
    client = FakeClient(
        [
            FakeResponse(
                {
                    "@graph": [{"@id": "a"}, {"@id": "b"}],
                    "knora-api:mayHaveMoreResults": True,
                }
            ),
            FakeResponse({"knora-api:mayHaveMoreResults": True}),
            FakeResponse({"@id": "c"}),
        ]
    )
    resources = p.fetch_class(client, "http://o/v2#Parent", "http://rdfh.ch/projects/x")  # type: ignore[arg-type]
    assert [r["@id"] for r in resources] == ["a", "b", "c"]
    assert [c["params"]["page"] for c in client.calls] == [0, 1, 2]
    assert client.calls[0]["params"]["resourceClass"] == "http://o/v2#Parent"
    assert client.calls[0]["headers"] == {
        "X-Knora-Accept-Project": "http://rdfh.ch/projects/x"
    }


def test_get_json_retries_then_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(p.time, "sleep", lambda _: None)
    client = FakeClient([FakeResponse({}, 503) for _ in range(p.MAX_TRIES)])
    with pytest.raises(RuntimeError, match="failed"):
        p.get_json(client, "/v2/resources")  # type: ignore[arg-type]
    assert len(client.calls) == p.MAX_TRIES


def test_resolve_project_selects_ontology() -> None:
    body = {
        "project": {
            "id": "http://rdfh.ch/projects/x",
            "ontologies": ["http://api.dasch.swiss/ontology/0856/SGB/v2"],
        }
    }
    client = FakeClient([FakeResponse(body)])
    assert p.resolve_project(client) == (  # type: ignore[arg-type]
        "http://rdfh.ch/projects/x",
        "http://api.dasch.swiss/ontology/0856/SGB/v2",
    )


# --- Output ---
def test_save_to_files_keeps_columns_and_joins_lists(tmp_path: Path) -> None:
    record = {column: "" for column in p.COLUMNS}
    record.update(objectid="a", creator=["x", "y&#59 z"])
    p.save_to_files([record], str(tmp_path / "m.csv"), str(tmp_path / "m.json"))
    with open(tmp_path / "m.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert list(rows[0]) == list(p.COLUMNS)
    assert rows[0]["creator"] == "x;y&#59 z"
    data = json.loads((tmp_path / "m.json").read_text(encoding="utf-8"))
    assert data[0]["creator"] == ["x", "y&#59 z"]


# --- PDF thumbnails ---
def tiny_pdf() -> bytes:
    pdf = p.pdfium.PdfDocument.new()
    pdf.new_page(200, 300)
    buffer = io.BytesIO()
    pdf.save(buffer)
    return buffer.getvalue()


class BytesResponse:
    def __init__(self, content: bytes, status: int = 200) -> None:
        self.content = content
        self.status = status

    def raise_for_status(self) -> None:
        if self.status >= 400:
            raise p.httpx2.HTTPError(f"status {self.status}")


class BytesClient:
    def __init__(self, response: BytesResponse) -> None:
        self.response = response
        self.calls = 0

    def get(self, url: str, **kwargs: Any) -> BytesResponse:
        self.calls += 1
        return self.response


PDF_RECORD = {
    "objectid": "m1_2",
    "object_location": "https://ingest.dasch.swiss/projects/0856/assets/abc/original",
}


def test_pdf_thumbnail_renders_jpeg(tmp_path: Path) -> None:
    client = BytesClient(BytesResponse(tiny_pdf()))
    path = p.pdf_thumbnail(client, PDF_RECORD, str(tmp_path))  # type: ignore[arg-type]
    assert path == (tmp_path / "abc.jpg").as_posix()
    assert (tmp_path / "abc.jpg").read_bytes()[:2] == b"\xff\xd8"


def test_pdf_thumbnail_uses_cached_file(tmp_path: Path) -> None:
    (tmp_path / "abc.jpg").write_bytes(b"cached")
    client = BytesClient(BytesResponse(b""))
    path = p.pdf_thumbnail(client, PDF_RECORD, str(tmp_path))  # type: ignore[arg-type]
    assert path.endswith("abc.jpg")
    assert client.calls == 0


def test_pdf_thumbnail_failure_returns_empty(tmp_path: Path) -> None:
    client = BytesClient(BytesResponse(b"", 503))
    assert p.pdf_thumbnail(client, PDF_RECORD, str(tmp_path)) == ""  # type: ignore[arg-type]
    bad = BytesClient(BytesResponse(b"not a pdf"))
    assert p.pdf_thumbnail(bad, PDF_RECORD, str(tmp_path)) == ""  # type: ignore[arg-type]


def test_pdf_thumbnail_becomes_parent_preview() -> None:
    parents = [resource("abb21535")]
    children = [resource("m21535_2")]
    records, _ = p.build_records(
        parents, children, LABELS, lambda record: "objects/thumbs/x.jpg"
    )
    parent, child = records
    assert child["image_thumb"] == child["image_small"] == "objects/thumbs/x.jpg"
    assert parent["image_thumb"] == "objects/thumbs/x.jpg"


def test_prune_thumbnails_deletes_unused_files(tmp_path: Path) -> None:
    (tmp_path / "keep.jpg").write_bytes(b"x")
    (tmp_path / "old.jpg").write_bytes(b"x")
    p.prune_thumbnails(
        [{"image_thumb": f"{tmp_path}/keep.jpg"}, {"image_thumb": ""}], str(tmp_path)
    )
    assert sorted(f.name for f in tmp_path.iterdir()) == ["keep.jpg"]


# --- ARKs and IIIF manifests ---
def image_resource(
    objectid: str,
    parent: dict[str, Any],
    dim: tuple[int, int] | None = (100, 200),
    perms: str = PUBLIC,
) -> dict[str, Any]:
    """Returns a synthetic image child with a public IIIF file value."""
    child = json.loads(json.dumps(resource("m10671_1")))
    child["SGB:hasIdentifier"] = text(objectid)
    child["SGB:linkToParentObjectValue"]["knora-api:linkValueHasTarget"] = {
        "@id": parent["@id"]
    }
    value = child["knora-api:hasStillImageFileValue"]
    value["knora-api:hasPermissions"] = perms
    for key, dimension in zip(("DimX", "DimY"), dim or (None, None), strict=True):
        value[f"knora-api:stillImageFileValueHas{key}"] = dimension
    value["knora-api:fileValueAsUrl"] = {
        "@value": "https://iiif.dasch.swiss:443/0856/x.jpx/full/max/0/default.jpg"
    }
    child["knora-api:arkUrl"] = child["knora-api:arkUrl"]
    return child


def manifests_for(*children: dict[str, Any], parent_id: str = "abb10671") -> Any:
    parent = resource(parent_id)
    return p.build_records([parent], list(children), LABELS)


def test_ark_urls_read_from_api() -> None:
    res = resource("abb10671")
    records, _ = p.build_records([res], [resource("m10671_1")], LABELS)
    assert records[0]["ark"] == res["knora-api:arkUrl"]["@value"]
    assert records[0]["ark_version"] == res["knora-api:versionArkUrl"]["@value"]
    assert records[1]["ark"].startswith(p.ARK_PREFIX)


def test_missing_ark_stops_export() -> None:
    broken = {k: v for k, v in resource("abb10671").items() if k != "knora-api:arkUrl"}
    with pytest.raises(ValueError):
        p.ark_urls(broken)


def test_wrong_ark_prefix_stops_export() -> None:
    with pytest.raises(ValueError):
        p.ark_urls({"knora-api:arkUrl": "https://example.org/ark:/1/x"})
    ark = p.ARK_PREFIX + "x"
    with pytest.raises(ValueError):
        p.ark_urls({"knora-api:arkUrl": ark, "knora-api:versionArkUrl": ark + "y"})


def test_missing_version_ark_is_empty() -> None:
    assert p.ark_urls({"knora-api:arkUrl": p.ARK_PREFIX + "x"}) == (
        p.ARK_PREFIX + "x",
        "",
    )


def test_manifest_single_image() -> None:
    parent = resource("abb10671")
    child = image_resource("m1", parent)
    records, manifests = p.build_records([parent], [child], LABELS)
    manifest = manifests["abb10671"]
    assert records[0]["iiif_manifest"] == manifest["id"]
    assert manifest["type"] == "Manifest"
    canvas = manifest["items"][0]
    assert (canvas["width"], canvas["height"]) == (100, 200)
    body = canvas["items"][0]["items"][0]["body"]
    assert body["service"][0]["type"] == "ImageService3"
    assert ":443" not in json.dumps(manifest)
    assert body["id"] == "https://iiif.dasch.swiss/0856/x.jpx/full/max/0/default.jpg"
    assert records[1]["iiif_manifest"] == ""


def test_manifest_canvas_order() -> None:
    parent = resource("abb10671")
    kids = [image_resource(i, parent) for i in ("m1_10", "m1_2")]
    _, manifests = p.build_records([parent], kids, LABELS)
    labels = [c["id"].rsplit("/", 1)[1] for c in manifests["abb10671"]["items"]]
    assert labels == ["m1_2", "m1_10"]


def test_restricted_image_has_no_canvas() -> None:
    parent = resource("abb10671")
    rv = image_resource("m1", parent, perms="RV knora-admin:UnknownUser")
    hidden = image_resource("m2", parent)
    del hidden["knora-api:hasStillImageFileValue"]
    assert p.viewable_image(rv) is None
    assert p.viewable_image(hidden) is None
    _, manifests = p.build_records([parent], [rv, hidden], LABELS)
    assert manifests == {}


def test_parent_without_images_has_no_manifest() -> None:
    assert p.build_manifest({"objectid": "x"}, []) is None
    records, manifests = p.build_records(
        [resource("abb21535")], [resource("m21535_2")], LABELS
    )
    assert manifests == {} and records[0]["iiif_manifest"] == ""


def test_image_without_dimensions_skipped(caplog: pytest.LogCaptureFixture) -> None:
    child = image_resource("m1", resource("abb10671"), dim=None)
    assert p.viewable_image(child) is None
    assert len(caplog.records) == 1


def test_manifest_rights() -> None:
    assert (
        p.iiif_rights({"https://creativecommons.org/licenses/by/4.0/"})
        == "http://creativecommons.org/licenses/by/4.0/"
    )
    assert p.iiif_rights({"http://rightsstatements.org/vocab/InC/1.0/"})
    assert p.iiif_rights({"http://rightsstatements.org/vocab/InC/1.0/", "x"}) == ""
    assert p.iiif_rights({"http://creativecommons.org/licenses/nope"}) == ""
    assert p.iiif_rights({"not a uri"}) == ""
    assert p.iiif_rights({""}) == ""


def test_metadata_value_html() -> None:
    value = p.html_value("[A&#59 [4]](https://x.org/a) <b>\nz")
    assert value == (
        '<span><a href="https://x.org/a">A; [4]</a> &lt;b&gt;<br/>z</span>'
    )
    assert p.html_value("[W](https://x.org/a_(b)) c") == (
        '<span><a href="https://x.org/a_(b)">W</a> c</span>'
    )
    assert p.html_value('[L](https://x.org/a"b)') == (
        '<span><a href="https://x.org/a&quot;b">L</a></span>'
    )
    assert p.html_value("plain") == "plain"
    assert p.join_values(["a", "<span>b</span>"]) == "<span>a<br/>b</span>"


def test_html_value_drops_unsafe_link_schemes() -> None:
    assert p.html_value("[L](javascript:alert(1))") == "<span>L</span>"
    assert p.html_value("[L](JaVaScRiPt:alert(1))") == "<span>L</span>"
    assert p.html_value("[L](data:text/html,x)") == "<span>L</span>"
    assert p.html_value("[L](java\tscript:x)") == "[L](java\tscript:x)"
    assert p.html_value("[M](mailto:a@x.org)") == '<span><a href="mailto:a@x.org">M</a></span>'
    assert p.html_value("[R](/items/a.html#b)") == '<span><a href="/items/a.html#b">R</a></span>'
    assert p.html_value("[Q](https://x.org/?a=1&b=2)") == (
        '<span><a href="https://x.org/?a=1&amp;b=2">Q</a></span>'
    )


def test_save_manifests_keeps_other_files(tmp_path: Path) -> None:
    target = tmp_path / "objects"
    (target / "thumbs").mkdir(parents=True)
    (target / "thumbs" / "a.jpg").write_text("x")
    (target / "old.json").write_text("{}")
    (tmp_path / "objects.tmp").mkdir()
    p.save_manifests({"new": {"id": 1}}, str(target), protected=())
    assert sorted(f.name for f in target.iterdir()) == ["new.json", "thumbs"]
    assert (target / "thumbs" / "a.jpg").exists()
    assert (tmp_path / "objects.tmp").exists()
    assert [f.name for f in tmp_path.iterdir() if f.name.startswith(".manifests-")] == []


def test_save_manifests_rejects_overlap_with_thumbnails(tmp_path: Path) -> None:
    thumbs = tmp_path / "objects" / "thumbs"
    thumbs.mkdir(parents=True)
    for target in (tmp_path / "objects", thumbs):
        with pytest.raises(ValueError):
            p.save_manifests({"new": {}}, str(target), protected=(str(thumbs),))
    assert thumbs.exists()


def test_save_manifests_removes_stale(tmp_path: Path) -> None:
    (tmp_path / "old.json").write_text("{}")
    p.save_manifests({"new": {"id": "ä"}}, str(tmp_path))
    assert [f.name for f in tmp_path.iterdir()] == ["new.json"]
    assert "ä" in (tmp_path / "new.json").read_text(encoding="utf-8")


def test_save_manifests_keeps_old_files_on_error(tmp_path: Path) -> None:
    (tmp_path / "old.json").write_text("{}")
    with pytest.raises(TypeError):
        p.save_manifests({"new": {"id": object()}}, str(tmp_path))
    assert (tmp_path / "old.json").exists()


def test_csv_columns_order() -> None:
    assert p.COLUMNS[-3:] == ("ark", "ark_version", "iiif_manifest")
    records, _ = p.build_records([resource("abb10671")], [resource("m10671_1")], LABELS)
    assert list(records[0]) == list(p.COLUMNS)


def test_manifest_urls_match_files(tmp_path: Path) -> None:
    parent = resource("abb10671")
    records, manifests = p.build_records(
        [parent], [image_resource("m1", parent)], LABELS
    )
    p.save_manifests(manifests, str(tmp_path))
    for record in records:
        if record["iiif_manifest"]:
            assert (tmp_path / record["iiif_manifest"].rsplit("/", 1)[1]).exists()
