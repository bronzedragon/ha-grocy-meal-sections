# Development roadmap

| Version | Milestone |
| --- | --- |
| 0.1.0 | Dynamic Grocy meal-plan section sensors |
| 0.1.1 | HACS metadata, Hassfest validation, automated tests |
| 0.1.2 | Home Assistant brand icon and removal of temporary brands-check exclusion |
| 0.2.0 | Retrieve recipe preparation and cooking durations |
| 0.3.0 | Calculated meal preparation start-time sensors with a 45-minute fallback |
| 0.4.0 | Meal preparation notification blueprint |
| 1.0.0 | Production release |

A section's configured time represents the intended serving time. When recipe timing is available, preparation start is serving time minus preparation and cooking durations; otherwise use a 45-minute fallback.
