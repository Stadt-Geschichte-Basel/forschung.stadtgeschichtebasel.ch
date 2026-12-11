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
    records = p.build_records(parents, list(reversed(children)), LABELS)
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
    records = p.build_records(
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
