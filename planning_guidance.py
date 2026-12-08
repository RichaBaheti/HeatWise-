"""Official resources and feasibility checks for draft project types."""
from dataclasses import dataclass

from reports import COOL_OPTIONS, TREE_PLANTING

NYC_HEAT = "https://www.nyc.gov/site/doh/health/emergency-preparedness/emergencies-extreme-weather-heat.page"
NYC_FOREST = "https://nycgovparks.org/sub_your_park/trees_greenstreets.html"


@dataclass(frozen=True)
class Guidance:
    purpose: str
    context: str
    prerequisites: str
    challenge: str
    resources: tuple[tuple[str, str], ...]


GUIDANCE = {
    "Shade assessment": Guidance(
        "Locate gaps in shade along a route people already use.",
        "Historical canopy describes an entire statistical area. Check actual shade at the places and hours people use the route.",
        "Check safe walking routes, ownership, clear sidewalk space and access. Ask residents which stops and crossings matter.",
        "Shade shifts by time of day and season. Avoid drawing conclusions from one walk.",
        (("NYC Parks urban forest and shade", NYC_FOREST), ("NYC street-tree rules", TREE_PLANTING)),
    ),
    "Tree stewardship and feasibility": Guidance(
        "Find opportunities to care for trees and learn what makes a planting site feasible.",
        "Low canopy can prompt field questions. It does not establish site suitability or predict cooling from a planting.",
        "Check ownership, underground and overhead utilities, accessibility, permits, agency review and maintenance. NYC Parks plants street trees on a cycle.",
        "Space and maintenance capacity may constrain options. Coordinate any work through the responsible agency or landowner.",
        (("NYC311 tree planting and permit guidance", TREE_PLANTING), ("NYC Parks tree services", NYC_FOREST)),
    ),
    "Extreme-heat awareness": Guidance(
        "Help neighbors find current official heat guidance and cooling options.",
        "Historical HVI describes relative neighborhood vulnerability. Use current alerts and official operating information for outreach.",
        "Confirm current hours and accessibility for any cooling location. Discuss translation, distribution and updates with partners.",
        "Cooling availability can change during a heat event. Direct readers to the live official finder and ask them to check before visiting.",
        (("NYC Health hot weather guidance", NYC_HEAT), ("External live NYC Cool Options finder", COOL_OPTIONS)),
    ),
    "Environmental education and outreach": Guidance(
        "Help participants understand what neighborhood environmental measures can show.",
        "The 2023 HVI category and 2021 canopy percentage describe different things and come from different periods.",
        "Choose accessible materials, verify source dates and give participants a way to respond without sharing personal details.",
        "Small groups may not represent the neighborhood. Summarize participation separately from environmental outcomes.",
        (("NYC Health hot weather guidance", NYC_HEAT), ("NYC Parks urban forest background", NYC_FOREST)),
    ),
}
