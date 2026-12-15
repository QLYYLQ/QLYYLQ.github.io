// Closing cords only. Use the original STEP axes and millimetres throughout.
// All the hinge axes in this drive are parallel to +X. The quaternion supplies
// the drum's rotation in the YZ plane (the atan2 also handles rounding of q).
const turn = t => 2 * Math.atan2(t[0], t[3]);
const TAU = 2 * Math.PI;

function world([x, y, z], t) {
  const a = turn(t), c = Math.cos(a), s = Math.sin(a);
  return [x + t[4], c * y - s * z + t[5], s * y + c * z + t[6]];
}

// Same tangency and winding convention as graph._drum. Start at the point
// where the cord leaves the drum and finish at the knot in its current pose.
function wrap(drum, near, transforms) {
  const {body, center, radius, knot, side} = drum;
  const t = transforms[body];
  const [x, y, z] = world(center, t);
  const dy = near[1] - y, dz = near[2] - z;
  const distance = Math.max(radius + 1e-6, Math.hypot(dy, dz));
  const tangent = Math.atan2(dz, dy) + side * Math.acos(radius / distance);
  const arc = side * ((side * (knot + turn(t) - tangent) % TAU + TAU) % TAU);
  const points = [];
  const steps = 40;
  for (let i = 0; i <= steps; i++) {
    const a = tangent + arc * i / steps;
    points.push([x, y + radius * Math.cos(a), z + radius * Math.sin(a)]);
  }
  return points;
}

// Ordered finger to actuator. The little finger terminates on lever_l1.
// Ring and middle follow stationary guides to separate grooves on rocker_l2.
export function paths(data, transforms) {
  return data.cords.map(({finger, diameter, nodes, carrier, drums}) => {
    const guides = carrier ? nodes.map(p => world(p, transforms[carrier])) : nodes;
    const points = wrap(drums[0], guides[0], transforms).reverse();
    for (const p of guides) points.push(p.slice());
    if (drums[1]) points.push(...wrap(drums[1], guides[guides.length - 1], transforms));
    return {finger, diameter, points};
  });
}
