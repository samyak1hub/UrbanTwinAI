# Spatial Data Quality

## Dataset

- Source: OpenStreetMap
- Study area: Central Nagpur pilot region
- Mapped buildings: 2,789
- Original GeoJSON preserved without modification

## Height metadata

| Height source | Buildings | Coverage |
|---|---:|---:|
| Default estimate | 2783 | 99.78% |
| OSM height tag | 2 | 0.07% |
| Estimated from OSM levels | 4 | 0.14% |

Usable height-related metadata is available for
6 buildings (0.22%).

The default modelled building height is 9 metres.
OSM tags and floor-based estimates are not
independently verified measurements.

## Dashboard improvements

- Height metadata coverage metric
- Default modelled height metric
- Separate height metadata distribution chart
- Improved classification explanations
- Explicit dataset quality disclosures
- Improved chart tooltip behaviour

## Validation

- ESLint passed
- TypeScript compilation passed
- Production build passed
- 53 backend regression tests passed
- Four browser regression suites passed
- 30 responsive overflow checks passed
- Analytics-specific assertions passed
- No reported JavaScript or API errors
- Docker v1.8 tested with 512 MiB RAM and one CPU
- No observed OOM termination or container restart

## Limitations

The 3D city model is illustrative, not a surveyed
or independently validated representation.

Height metadata coverage is limited.
Percentages may not sum to 100 due to rounding.

Browser assertions verify dashboard values,
chart presence, legends and quality disclosures,
but not every plotted bar's numerical value.

Responsive checks do not constitute complete
visual or accessibility testing.

Ten external OpenStreetMap tile requests were
aborted during smoke testing. Their cause was
not established.

Container memory readings are snapshots,
not peak-memory measurements.

## Regression evidence

- [Browser regression](benchmarks/spatial-quality/browser-regression.txt)
- [Analytics regression](benchmarks/spatial-quality/analytics-regression.txt)
- [Analytics dashboard](benchmarks/spatial-quality/analytics-dashboard.png)
- [Container health](benchmarks/spatial-quality/container-health.txt)
