"""Tests for the HTML-mirror fallback parser used when apibay is unreachable."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("KRAKEN_NO_BG", "1")

import app as kraken  # noqa: E402

SAMPLE = """
<tbody>
<tr>
<td class="vertTh"><a href="https://thepiratebay.party/browse/207" title="More">Movies</a></td>
<td><a href="https://thepiratebay.party/torrent/85179133/GODZILLA_MINUS_ZERO" title="Details for GODZILLA MINUS ZERO (2026) 1080p">GODZILLA MINUS ZERO (2026) 1080p</a>
</td>
<td>11-27&nbsp;23:54</td>
<td><nobr><a href="magnet:?xt=urn:btih:ABCDEF0123456789ABCDEF0123456789ABCDEF01&dn=x" title="Download this torrent using magnet"><img src="m.gif"></a></nobr></td>
<td align="right">2.3&nbsp;GiB</td>
<td align="right">276</td>
<td align="right">319</td>
<td><a href="/user/someone/" title="Browse someone">someone</a></td>
</tr>
</tbody>
"""


def test_parse_tpb_html_row():
    res = kraken.parse_tpb_html(SAMPLE)
    assert len(res) == 1
    r = res[0]
    assert r["id"] == "85179133"
    assert r["name"] == "GODZILLA MINUS ZERO (2026) 1080p"
    assert r["size"] == int(2.3 * 1024 ** 3)
    assert r["size_h"] == "2.3 GB"
    assert r["seeders"] == 276
    assert r["leechers"] == 319
    assert r["category"] == "207"
    assert r["added"] == "11-27 23:54"
    assert r["magnet"] == "magnet:?xt=urn:btih:ABCDEF0123456789ABCDEF0123456789ABCDEF01&dn=GODZILLA%20MINUS%20ZERO%20%282026%29%201080p"


def test_parse_tpb_html_empty():
    assert kraken.parse_tpb_html("<html><body>no results</body></html>") == []
