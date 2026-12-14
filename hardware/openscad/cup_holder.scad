// MilkConduct: cup holder that keeps the conductivity and temperature probes at a fixed depth
// CAD drafted. Rendered to STL; not sliced or printed. Check every dimension against the real part first.
cup_d = 60;      // mm, inner diameter of the sample cup (measure yours)
probe_d = 12;     // mm
lid_t = 4;
module lid() {
  difference() {
    cylinder(d=cup_d+8, h=lid_t, $fn=80);
    translate([-10,0,-1]) cylinder(d=probe_d+0.3, h=lid_t+2, $fn=48);
    translate([10,0,-1]) cylinder(d=probe_d+0.3, h=lid_t+2, $fn=48);
  }
}
lid();
