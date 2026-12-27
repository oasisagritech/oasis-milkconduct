// MilkConduct: cup holder that keeps the conductivity and temperature probes at a fixed depth
// CAD drafted. Rendered to STL; not sliced or printed. Check every dimension against the real part first.
// Revision 3 (2026-12-18): 2.4 mm closed web with a 4 mm rim, a 4 mm collar round the probe holes
// and four ribs; rounded and chamfered edges. Same diameter, probe holes, spacing and 4 mm grip length.

// ---------- material profile: https://oasisagritech.org/designs/print-guide/ ----------
// Starting values, not print-tested. Export mating parts with the same profile.
material_profile = "PLA_BENCH";  // "PLA_BENCH" (geometry as drawn) | "PETG_FIELD" | "ASA_FIELD"
shrink_comp = -1;                // added size in percent; -1 = profile value (ASA 0.3, others 0)
fit_clearance = -1;              // added radial clearance in mm on sliding and snap fits; -1 = profile value
mat_shrink = shrink_comp >= 0 ? shrink_comp : material_profile == "ASA_FIELD" ? 0.3 : 0;
mat_fit = fit_clearance >= 0 ? fit_clearance : material_profile == "ASA_FIELD" ? 0.2 : material_profile == "PETG_FIELD" ? 0.1 : 0;
assert(material_profile == "PLA_BENCH" || material_profile == "PETG_FIELD" || material_profile == "ASA_FIELD", "unknown material_profile");
module mat_scale() { scale((1 + mat_shrink / 100) * [1, 1, 1]) children(); }
cup_d = 60;      // mm, inner diameter of the sample cup (measure yours)
probe_d = 12;     // mm
lid_t = 4;        // height at the rim and round the probe holes (unchanged)
web_t = 2.4;
eps = 0.05;
od = cup_d + 8;
collar = 3;       // collar wall round each probe hole
module lid() {
  difference() {
    union() {
      // web: 0.6 mm chamfer on the bed edge
      cylinder(d1=od-1.2, d2=od, h=0.6+eps, $fn=120);
      translate([0,0,0.6]) cylinder(d=od, h=web_t-0.6, $fn=120);
      // rim with a softened top edge
      difference() {
        union() {
          translate([0,0,web_t-eps]) cylinder(d=od, h=lid_t-web_t-0.6+eps, $fn=120);
          translate([0,0,lid_t-0.6]) cylinder(d1=od, d2=od-1.2, h=0.6, $fn=120);
        }
        translate([0,0,web_t-1]) cylinder(d=od-2*2.4, h=lid_t, $fn=120);
      }
      // collar round both probe holes, filleted, softened top edge
      hull() for (x=[-10,10]) {
        translate([x,0,web_t-eps]) cylinder(d=probe_d+0.3+2*collar, h=lid_t-web_t-0.6+eps, $fn=64);
        translate([x,0,lid_t-0.6]) cylinder(d1=probe_d+0.3+2*collar, d2=probe_d+0.3+2*collar-1.2, h=0.6, $fn=64);
      }
      // four ribs from the collar out to the rim, rounded tops
      intersection() {
        cylinder(d=od-2, h=lid_t, $fn=120);
        for (r=[[-10, 135], [-10, 225], [10, 45], [10, 315]]) translate([r[0], 0, web_t-eps]) rotate([0,0,r[1]])
          hull() for (l=[0, 40]) translate([l, 0, 0]) {
            cylinder(d=2.4, h=lid_t-web_t-1.2+eps, $fn=16);
            translate([0, 0, lid_t-web_t-1.2]) scale([1, 1, 1]) sphere(d=2.4, $fn=16);
          }
      }
    }
    translate([-10,0,-1]) cylinder(d=probe_d+0.3+2*mat_fit, h=lid_t+2, $fn=48);
    translate([10,0,-1]) cylinder(d=probe_d+0.3+2*mat_fit, h=lid_t+2, $fn=48);
  }
}
mat_scale() lid();
