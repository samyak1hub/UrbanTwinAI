import type { RoadProperties } from './TrafficMap'

export function roadLabel(road?: RoadProperties) {
  if (!road) return 'Road segment'
  const name = road.name && road.name !== 'Unnamed road' ? road.name : road.osm_name_en || road.osm_official_name || road.osm_name_mr || road.osm_name_hi || road.osm_alt_name
  return name || [road.osm_highway?.replace(/_/g, ' ') || 'Unclassified', 'road', road.osm_ref || road.edge_id].join(' · ')
}

