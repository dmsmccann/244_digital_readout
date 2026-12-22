---
name: model-244-restoration
description: Restore and review the Ten-Tec Model 244 Digital Readout in KiCad using factory scans, board photos and live project files. Use for 80314 logic, 80315 display, 80316 mode switching, Model 540 accessory wiring, legacy symbol selection, counter timing, multiplexed display faults and calibration.
---

# Model 244 restoration

Preserve Ten-Tec's circuit, drawing conventions and assembly boundaries. Keep factory
specifications, the saved KiCad design and observations from the user's unit distinct.

## Establish the evidence

1. Check project instructions, the root sheet, relevant children, local libraries
   and editor locks. Read [the source map](references/source-map.md) for the
   manual pages, board orientations, timing and plug variants.
2. Identify the assembly, operating mode and applicable hardware revision.
   Resolve wiring against the factory schematic and main diagram together.
   Use the service text, voltage chart, photographs and exact device datasheets
   to check pin assignments and function. Record discrepancies between sources.
3. Try PDF text first. For scans, render the relevant region at high resolution.
   Include adjacent connections, handwritten notes, dashed outlines and view
   legends. Cite PDF and printed page numbers. Flag indistinct marks explicitly.
4. For missing values, state assumptions, calculation, range and confidence.
   Label estimates in the design. Seek primary manufacturer sources before
   relying on secondary descriptions.

## Trace and diagnose

- Follow each terminal across the board boundary to its actual destination.
  Record factory terminal, KiCad reference and pin, root net, far endpoint and
  intervening parts. Check every branch of shared power and return nets.
  Distinguish a documented harness from a drawn connection and a tested cable.
- For counting faults, trace input conditioning, division, gate, transfer,
  preset and display. Check pulse polarity and timing at the IC pins.
  Compare COUNT with the selected band before interpreting a frequency error.
- For display faults, separate a shared segment failure from a digit enable
  failure. Verify the viewing side before assigning digit numbers.
- For bench work, start with the manual's diagnostic checks. Give the test
  conditions, expected reading and decision criterion before suggesting an
  adjustment. Keep predictions and simulations separate from measurements.

## Reconstruct and verify

- Keep reviews read-only. For requested edits, preserve unrelated work, check
  for active `~*.lck` files and coordinate before rewriting open documents.
  Never restore a backup over newer work without direction.
- Retain factory placement, labels and connector order where practical.
  Preserve factory identities in a cross-reference if repeated local designators
  require unique KiCad references across boards.
- Number every board component as the designator prefix, final two digits of
  the assembly number, a hyphen and the factory component number. For 80314,
  R1 becomes R14-1, IC-3 becomes IC14-3 and TP1 becomes TP14-1. Use R15-1
  on 80315 and R16-1 on 80316. Apply this to terminals too, such as J14-1.
  Keep factory terminal names, signal labels, pin numbers and quoted drawing
  annotations unchanged. Use the same references in board notes and checks.
- Match the physical package, pin numbers, logic polarity, power pins, LED
  common connections and switch contacts. Use a project-local custom symbol
  when a stock part misrepresents the device. Keep ganged contacts synchronized.
- After changes, export a fresh root netlist and run KiCad ERC. Compare affected
  pin memberships and findings against the baseline. For visual work, compare
  a rendered sheet to the scan as well. Report any unavailable checks.
- Lead with the requested finding or recommendation. Give evidence, exact
  pin mappings, any uncertainty and the smallest check that could resolve it.
  For a board review, summarize drawing fidelity, wiring, component data,
  documentation and validation separately, then number corrective actions.
