# Print Parameters & QC Checklist for AM Implants

General public-knowledge checklist aligned with FDA's *Technical Considerations for
Additive Manufactured Medical Devices* (2017) and common AM practice. Not a substitute
for a validated quality system (e.g. ISO 13485) or device-specific requirements.

## Design & file preparation
- [ ] Imaging/segmentation parameters documented (slice thickness, threshold) for patient-specific devices
- [ ] Design inputs frozen: anatomy, load case, pore size/porosity targets, minimum wall/strut thickness vs process capability
- [ ] Build orientation chosen for critical surfaces; supports kept off articulating/bone-contact faces where possible
- [ ] File integrity: watertight mesh, units verified (mm), version/hash recorded

## Powder / feedstock (metal PBF)
- [ ] Powder lot traceability; chemistry and particle-size distribution within specification (e.g. ASTM F2924/F3001)
- [ ] Reuse cycles tracked; sieving and oxygen pickup controlled per validated limits
- [ ] Storage humidity/temperature logged; cross-contamination prevention between alloys

## Build
- [ ] Machine calibrated/qualified (laser power, scan speed, layer thickness, inert-gas oxygen level logged)
- [ ] Witness coupons built with the job for tensile/chemistry verification
- [ ] Build interruptions and alarms recorded; aborted builds dispositioned, not silently restarted

## Post-processing
- [ ] Stress relief / HIP cycle per validated recipe, recorded with time-temperature profile
- [ ] Support removal without damaging lattice; loose-powder removal verified (e.g. flushing, ultrasonic, CT or weight check)
- [ ] Surface finishing specified per zone (articulating polished, bone-contact rough, edges deburred)
- [ ] Cleaning validated; residues and blasting media controlled

## Inspection & release
- [ ] Dimensional inspection vs CAD (CMM/optical/CT for internal lattice)
- [ ] Porosity/pore-size verification on samples (gravimetric, micro-CT, or metallography)
- [ ] Mechanical test results from witness coupons within specification
- [ ] Biocompatibility file current (ISO 10993 series) for final finished device
- [ ] Sterilization validated for the geometry (porous structures challenge EtO/steam penetration)
- [ ] Labeling/UDI, traceability from powder lot to patient/device serial complete
