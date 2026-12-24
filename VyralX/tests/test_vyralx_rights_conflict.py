import pytest
from app.services import remix_flow as flow

@pytest.mark.parametrize("name,url,platform,expected", [
    ("Creative Commons / public domain (see licence URL)", "https://creativecommons.org/licenses/by-nc/4.0/", "internet_archive", False),
    ("Creative Commons / public domain (see licence URL)", "https://creativecommons.org/licenses/by-nd/4.0/", "internet_archive", False),
    ("Public domain", "https://creativecommons.org/licenses/by-nd/4.0/", "wikimedia_commons", False),
    ("CC BY-NC 4.0", "https://creativecommons.org/licenses/by/4.0/", "wikimedia_commons", False),
    ("CC BY-SA", "https://creativecommons.org/licenses/by-nc-sa/4.0/", "wikimedia_commons", False),
    ("CC BY-ND", "https://creativecommons.org/licenses/by-nd/4.0/", "nasa", False),
    ("CC BY-NC", "", "owner_upload", False),
    ("CC-BY-NC", "", "wikimedia_commons", False),
    ("Creative Commons Attribution-NonCommercial", "https://creativecommons.org/licenses/by/4.0/", "wikimedia_commons", False),
    ("Creative Commons Attribution-NoDerivatives", "https://creativecommons.org/publicdomain/zero/1.0/", "wikimedia_commons", False),
    ("CC BY-SA 4.0", "https://creativecommons.org/licenses/by-sa/4.0/", "wikimedia_commons", True),
    ("CC0", "https://creativecommons.org/publicdomain/zero/1.0/", "wikimedia_commons", True),
    ("CC BY 4.0", "https://creativecommons.org/licenses/by/4.0/", "wikimedia_commons", True),
    ("Public Domain — NASA (U.S. Government work)", flow.NASA_MEDIA_GUIDELINES, "nasa", True),
    ("Owner upload", "", "owner_upload", True),
    ("All rights reserved", "", "wikimedia_commons", False),
])
def test_licence_metadata_and_stored_gate(name, url, platform, expected):
    actual_class, allowed, _ = flow.classify_license(name, url, platform)
    assert allowed is expected
    # Explicit canonical fixture classes for the positive cases. Restrictive
    # metadata must still fail even if the stored class claims public domain.
    positive_classes = {
        "CC BY-SA 4.0": "cc_by_sa",
        "CC0": "public_domain",
        "CC BY 4.0": "cc_by",
        "Public Domain — NASA (U.S. Government work)": "public_domain",
        "Owner upload": "owner",
    }
    stored_class = positive_classes[name] if expected else "public_domain"
    if expected:
        assert actual_class == stored_class
    record = flow.ProvenanceRecord(
        platform=platform, title="Synthetic", author="Test",
        source_page_url="https://example.invalid/source",
        media_url="https://example.invalid/video.mp4", license_name=name,
        license_url=url, retrieved_at="2026-12-23",
        license_class=stored_class, allowed=True,
    )
    if expected:
        record.require_candidate()
    else:
        with pytest.raises(ValueError):
            record.require_candidate()


@pytest.mark.parametrize("slug,expected_class,allowed", [
    ("by/4.0/", "cc_by", True),
    ("by-sa/4.0/", "cc_by_sa", True),
    ("by-nc/4.0/", "cc_noncommercial", False),
    ("by-nd/4.0/", "cc_noderivatives", False),
    ("by-nc-sa/4.0/", "cc_noncommercial", False),
    ("unrecognized/4.0/", "unknown", False),
])
def test_archive_adapter_keeps_licence_class(monkeypatch, slug, expected_class, allowed):
    def mock_fetch(url, params=None):
        if url == flow.ARCHIVE_SEARCH:
            return {"response": {"docs": [{
                "identifier": "synthetic", "title": "Synthetic", "creator": "Test",
                "licenseurl": "https://creativecommons.org/licenses/" + slug,
            }]}}
        assert url == flow.ARCHIVE_METADATA + "/synthetic"
        return {"files": [{"name": "synthetic.mp4", "size": "1"}]}
    monkeypatch.setattr(flow, "_http_get_json", mock_fetch)
    record, = flow._archive_search("synthetic", 1)
    assert record.allowed is allowed
    assert record.license_class == expected_class
    assert "public domain" not in record.license_name.casefold()
