const diagrams = import.meta.glob<string>('../figures/*.png', { eager: true, import: 'default' })

const alt: Record<string, string> = {
  sphericalCoordinates: 'Radius r, polar angle θ from the z axis, and azimuth φ in the xy plane',
  ConvexHull: 'Convex boundary around a set of points',
  PolygonCut: 'Directed cut from s to e with the removed edges dashed',
  SegmentDistance: 'Shortest path from p to endpoint e of segment se',
  SegmentIntersection: 'Segments s1–e1 and s2–e2 intersect at r1',
  circumcircle: 'Circle with center c passing through A, B and C',
  lineDistance: 'Perpendicular distance from p to the line through s and e',
  lineIntersection: 'Lines through s1, e1 and s2, e2 intersect at r',
  linearTransformation: 'Mapping p0 and p1 to q0 and q1 and transforming point r',
}

export function Diagram({ name }: { name: string }) {
  const src = diagrams[`../figures/${name}.png`]
  if (!src) return null
  return <img className="diagram" src={src} alt={alt[name] ?? name} width="170" height="170" />
}
