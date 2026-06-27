# KORVEX™ HR-7 Recirculating Vapor Turbocompressor
## Operations, Instrumentation and Condition-Interpretation Manual

**Manufacturer:** Vantyr Rotodynamics — Process Machinery Division
**Document:** VR-HR7-OM, Revision F
**Applies to:** HR-7 frame, build series 3 (controller firmware Regdyne 4.x)
**Classification:** Internal engineering reference

---

> This document describes the construction, instrumentation, operating behavior and characteristic degradation patterns of the HR-7 turbocompressor. It is written for process and rotating-equipment engineers who must judge the operating condition of the unit from instrument data. It deliberately favors causal and qualitative description over fixed thresholds, because the meaning of any single reading on this machine depends on operating mode, recent history, and the behavior of the other channels around it.

---

## 1. Overview

### 1.1 Name and designation
The KORVEX HR-7 is a single-shaft, three-stage hybrid axial–centrifugal turbocompressor designed for closed-loop thermal recompression service. Within Vantyr documentation it is referred to as the *HR-7 frame*; field tags usually read `C-HR7-xxx`.

### 1.2 Purpose
The HR-7 raises the pressure of a low-density process vapor so that the vapor can be returned to an upstream thermal stage and reused, rather than condensed and re-evaporated. In effect, the machine recycles the latent energy already present in the vapor by lifting it across a moderate pressure ratio at high volumetric throughput. The economic value of the unit comes from running continuously and close to its aerodynamic design point; it is not intended for frequent start–stop duty.

### 1.3 Working medium
The machine is configured for **Medium V-7**, a synthetic process vapor of moderate molecular weight (nominally ~52 g/mol) and low ratio of specific heats. Medium V-7 is mildly hygroscopic and tends to carry traces of condensable heavies. Two consequences matter throughout this manual: the vapor can deposit a thin film on flow surfaces over weeks of operation, and small changes in suction density (from temperature or moisture) shift the machine's aerodynamic behavior more than the operator might expect.

### 1.4 Typical applications
HR-7 units are installed in recompression loops on continuous thermal-separation plants, in closed solvent-recovery circuits, and in pilot energy-recovery skids. In all of these the machine sees a relatively stable suction composition and is expected to hold a discharge pressure setpoint while the rest of the loop varies around it.

### 1.5 General principle of operation
Process vapor enters the suction nozzle through a ring of variable inlet guide vanes (IGVs), passes through one axial stage and two centrifugal stages on a common shaft, and leaves through the discharge volute. A variable-frequency drive turns the shaft through a dry magnetic coupling. The IGVs pre-swirl the incoming vapor and are the machine's primary means of trimming capacity without changing speed. An anti-surge recycle line returns discharge vapor to suction when throughput falls too low to keep the machine clear of aerodynamic instability. A pressurized lubrication system feeds the journal and thrust bearings, and a coolant circuit removes heat from the lube oil and from the inter-stage region.

### 1.6 Principal components (as seen by the operator)
At the level of instrumentation, the engineer interacts with: the **drive** (speed and motor current), the **rotor and casing** (vibration, axial position, process pressures and temperatures), the **lubrication system** (oil pressure, oil temperature, bearing-metal temperature), the **cooling system** (coolant flow and temperature), and the **control surfaces** (IGV position, recycle-valve position, seal-gas pressure). The remainder of this manual is built around understanding what those readings mean together.

---

## 2. Architecture

The HR-7 is organized into a small number of interacting subsystems. Mechanical depth beyond what is given here is rarely needed to interpret operating data.

### 2.1 Drive unit
A variable-frequency electric motor drives the shaft through a dry magnetic coupling. The coupling transmits torque without physical contact, which removes one common source of misalignment force but also means the drive cannot mask a developing mechanical problem in the rotor by "binding." Motor current is the most direct proxy for the torque the machine is absorbing, and therefore for aerodynamic load, but it also reflects speed and, to a lesser degree, the health of the drive itself.

### 2.2 Rotor and compression chamber
The rotor carries one axial stage followed by two centrifugal impellers inside a horizontally split casing. The axial stage does most of the volumetric work at low pressure; the centrifugal stages provide the pressure rise. Because the three stages share one shaft, anything that changes the mass or balance of the rotor — deposits, erosion, a loosened component — tends to show up as a *rotational* effect (vibration synchronized to shaft speed) rather than as a process effect alone.

### 2.3 Hydraulic actuation system
The inlet guide vanes are positioned by a hydraulic actuator driven from the lube-oil supply through a dedicated control valve. IGV position is therefore mechanically coupled to oil-system health: a weak or contaminated oil supply can make the vanes sluggish or cause them to drift, and a commanded IGV position that the vanes do not actually reach is one of the more deceptive conditions on the machine.

### 2.4 Lubrication system
A motor-driven pump circulates oil from a reservoir through a cooler and filters to the journal bearings, the thrust bearing, and the IGV actuator. Supply pressure, supply temperature and reservoir level are instrumented. The lube system is the machine's circulatory system: nearly every mechanical subsystem depends on it, so lube faults rarely stay local. Oil also ages — it oxidizes, absorbs moisture, and loads its filters — so the lube system has a slow, expected drift superimposed on its fast behavior.

### 2.5 Cooling system
A coolant loop removes heat from the lube-oil cooler and from a jacket around the inter-stage region. Coolant flow and supply/return temperatures are instrumented. The cooling system has a long thermal time constant: changes in coolant condition show up as slow temperature creep across several channels rather than as a sharp event, which makes early cooling problems easy to overlook and easy to confuse with other slow degradations.

### 2.6 Electronic controller (Regdyne)
The Regdyne controller closes loops on discharge pressure (via IGV and speed), on surge margin (via the recycle valve), and on the protective functions (vibration, axial position, bearing temperature, lube pressure). It also performs the start sequence and the controlled stop. The controller acts on the same signals the engineer reads, so its actions are part of the data: an IGV that keeps opening, a recycle valve that will not close, or a speed that is being held back are all visible evidence of what the controller is "seeing."

---

## 3. Sensors

This section describes what each instrument measures, how it normally behaves, what limits its trustworthiness, and how it relates to the others. Nominal figures are given as orientation for steady operation near the design point; they are not alarm settings and should not be read as such. The same numeric value can be perfectly normal in one mode and a warning in another.

### 3.1 Shaft speed — N (rpm)
Rotational speed of the single shaft. Operating range spans roughly 6,800–12,600 rpm, with the usual continuous band near 11,400 rpm. Speed is commanded by the drive, so it is normally a *cause* rather than a *symptom* — but when the controller holds speed below its command to respect another limit, the gap between commanded and actual speed becomes a symptom in its own right. Speed sets the frequency at which most rotational defects appear in the vibration signal, so it must be known to interpret vibration at all.

### 3.2 Drive current — I (A)
Current drawn by the motor. Continuous operation typically sits in the 180–260 A band, against a full-load rating near 310 A. Current rises with aerodynamic load, with speed, and with any mechanical drag. It is a sensitive but non-specific channel: it tells you the machine is working harder, not why. Current reads slightly noisy by nature; short excursions of a few amperes mean little, while a sustained shift relative to the same speed and IGV position is meaningful.

### 3.3 Suction pressure — P_s (kPa abs)
Static pressure at the suction nozzle, nominally around 145 kPa abs. P_s is largely set by the upstream loop, so the machine often has to accommodate it rather than control it. Falling suction pressure thins the vapor, reduces the mass the machine moves per revolution, and pushes the operating point toward surge unless the controller responds. Suction pressure should always be read together with suction temperature, because the two together determine vapor density.

### 3.4 Discharge pressure — P_d (kPa abs)
Static pressure at the discharge volute, nominally around 620 kPa abs, giving a pressure ratio near 4.3. P_d is usually the controlled variable. A discharge pressure held at setpoint tells you the control loop is coping; what it costs to hold it — in IGV opening, in speed, in current — often tells you more than the pressure itself. A discharge pressure that sags despite the controller opening everything available is a sign the machine has lost capability.

### 3.5 Stage pressure ratio / inter-stage pressure
Pressure measured between the axial and first centrifugal section. It allows the overall lift to be split between the front and back of the machine. A normal machine distributes its pressure rise in a stable proportion; a shift in that split — the front stage doing less, the back stages doing more, or vice versa — points to where a problem lives even when the overall discharge pressure still looks acceptable.

### 3.6 Suction and discharge temperatures — T_s, T_d (°C)
Process vapor temperature before and after compression. Suction temperature is mostly imposed by the upstream loop; discharge temperature is the result of the compression work plus inefficiency. For a given pressure ratio, the *rise* from T_s to T_d reflects how efficiently the machine is compressing: an efficient machine produces a smaller temperature rise for the same lift, a degraded one produces more heat for the same result. Discharge temperature responds slowly relative to pressure, so it lags load changes by minutes.

### 3.7 Radial vibration — V_x, V_y (mm/s RMS)
Casing or shaft vibration at each main bearing, in two perpendicular directions. Steady operation typically shows roughly 1.5–3.0 mm/s RMS, but the *level alone is less informative than its frequency content and its trend*. Vibration synchronized to shaft speed usually points to balance or rotor condition; vibration at fractions of shaft speed points to oil-film or instability phenomena; broadband or high-frequency content points to rolling contact or rub. Vibration is the richest diagnostic channel on the machine and also the most easily misread, because many different faults raise the overall number.

### 3.8 Axial (thrust) position — Z (µm)
Axial displacement of the rotor relative to the thrust bearing, nominally within ±50 µm of the reference position. The thrust bearing carries the net aerodynamic push of the stages. Axial position therefore reflects the balance of forces inside the machine: a steady creep in one direction suggests the aerodynamic load distribution is changing or that the thrust bearing is wearing, while sudden steps suggest mechanical contact or a transient load event. Small axial movement accompanies every load change and is expected.

### 3.9 Lube-oil supply pressure — P_oil (bar)
Pressure of oil delivered to the bearings and IGV actuator, nominally near 2.4 bar. This is a protective channel: bearings and the hydraulic actuator depend on it directly. Oil pressure normally holds steady; slow decline suggests pump wear, filter loading, internal leakage, or thinning oil, while a fast drop is treated as an emergency by the controller. Because the same oil feeds the IGV actuator, low oil pressure and sluggish vane response often appear together.

### 3.10 Lube-oil supply temperature — T_oil (°C)
Temperature of oil leaving the cooler toward the bearings, nominally 45–55 °C. Oil temperature is governed by the heat the bearings reject and by the cooling system's ability to remove it. It moves slowly. Rising oil temperature is therefore an early, non-specific indicator that either the bearings are generating more heat or the cooling is removing less — two very different causes that this single channel cannot tell apart.

### 3.11 Bearing-metal temperature — T_brg (°C)
Temperature measured in the bearing babbitt, nominally 70–90 °C. This is more local and more responsive than oil temperature and is one of the best early indicators of a developing bearing problem, but only when read against oil temperature: a bearing running hot *while the oil supply is normal* implicates the bearing itself, whereas a bearing running hot *because the oil arrives hot* implicates the lube or cooling system. The two thermal channels are only meaningful as a pair.

### 3.12 Coolant flow and temperature — Q_c (L/min), T_c (°C)
Flow and supply temperature of the cooling medium, nominally around 120 L/min. Coolant condition sits upstream of every temperature on the machine. A coolant restriction or a warm coolant supply will, over tens of minutes, raise oil temperature, then bearing-metal temperature, then discharge temperature — a slow thermal wave moving through otherwise unrelated channels. Coolant flow is sometimes weakly instrumented and prone to its own drift, so it deserves corroboration before being trusted.

### 3.13 Inlet guide vane position — IGV (%)
Commanded and actual angular position of the inlet guide vanes, 0 % (most closed) to 100 % (most open). IGV position is the machine's main capacity trim. It is both an actuator and a diagnostic: how far open the vanes must be to hold discharge pressure tells you how much margin the machine has left. A divergence between *commanded* and *actual* IGV position is one of the most informative single observations available, because it exposes problems in the hydraulic actuator and oil supply that no process channel shows directly.

### 3.14 Recycle (anti-surge) valve position — RV (%)
Position of the valve that returns discharge vapor to suction. The controller opens it to keep the machine away from surge when throughput is low. A recycle valve that opens on its own, or refuses to close as load recovers, is the controller telling you it perceives the machine to be near instability — whether or not that perception is correct.

### 3.15 Seal-gas pressure — P_seal (kPa)
Pressure of the buffer gas that keeps process vapor from migrating along the shaft into the bearing housing, normally maintained a few tens of kPa above local process pressure. A falling seal-gas differential allows process vapor to reach the oil and the bearings, which contaminates the oil and can warm the bearings — so a seal problem often announces itself first through the lube system, not through the seal channel.

### 3.16 General notes on trusting instruments
Every channel on this machine can drift, stick, or fail in a way that mimics a real process change. The discipline that protects against this is consistency-checking: a genuine operating change almost always leaves a coordinated trace across several physically related channels, whereas an instrument fault typically moves one channel while its physical neighbors stay put. When a single reading changes and nothing that should accompany it does, the instrument itself is a live hypothesis.

---

## 4. Modes of Operation

The HR-7 passes through several distinct operating states. The same sensor value carries a different meaning in each, so the mode must be established before any reading is judged. The controller manages the transitions, but the engineer is expected to recognize them from the data alone.

### 4.1 Pre-lube and initialization
Before the shaft turns, the lube pump runs to establish oil pressure and the controller verifies its protective channels. Speed and current are zero, oil pressure rises to its normal band, oil and bearing temperatures sit near ambient or near their last-run values, and the IGVs are typically near their closed position. The defining feature of this mode is a healthy lube system with no rotation.

### 4.2 Startup ramp
The drive accelerates the shaft toward operating speed with the IGVs restrained and the recycle valve open to keep the machine in a safe, low-throughput region. Current shows a pronounced transient as the rotor accelerates; vibration passes through one or more elevated regions as the shaft sweeps through its natural frequencies, then settles. Brief, repeatable vibration peaks during the ramp are an expected feature of acceleration, not evidence of a fault.

### 4.3 Warm-up
At or near speed but before full load, the machine circulates vapor through the recycle line while its metal temperatures climb toward steady values. Pressures are modest, current is moderate, and the temperature channels — oil, bearing, discharge — drift upward over several minutes. The key signature of warm-up is *temperatures still moving while pressures and speed are already steady*; judging thermal channels against their warm-up values rather than their final values is a common source of false alarms.

### 4.4 Nominal operation
The machine holds discharge pressure at setpoint with the recycle valve closed, IGVs partly open, speed in its continuous band, and all temperatures settled. This is the reference state against which most interpretation is done. In nominal operation the channels are not perfectly flat — small coordinated ripples in pressure, current and IGV position are the normal texture of a machine actively holding a setpoint.

### 4.5 High-load operation
When the loop demands more throughput, the controller opens the IGVs and may raise speed. Current rises, discharge temperature climbs, and the machine runs hotter throughout. Vibration may increase modestly with the higher aerodynamic forces. The important point is that *many channels move together and in the expected directions*; the elevated readings of high-load operation only become suspicious when they fail to track load, or when one channel moves much more than the load change would justify.

### 4.6 Economy / turndown operation
When demand is low, the machine runs at reduced speed and/or partly closed IGVs to save energy, with the recycle valve modulating to keep the operating point clear of surge. Currents and temperatures are lower, but surge margin is thinner, so the machine is more sensitive to disturbances. Reduced readings here are normal; what matters is how much recycle the controller needs to stay stable.

### 4.7 Recycle / anti-surge operation
Whenever throughput falls toward the machine's stability limit, the recycle valve opens to circulate vapor and keep flow up through the stages. This can occur within other modes rather than as a separate state. Its signature is discharge vapor returning to suction: suction temperature creeps up as warm recycle arrives, current and discharge pressure hold while net delivered flow drops, and the recycle valve sits open. Recognizing recycle is essential, because its symptoms overlap with genuine faults.

### 4.8 Cooldown
On a controlled stop, the machine is unloaded, the recycle valve opens, speed is reduced, and the unit circulates to shed heat before the shaft is brought to rest. Temperatures fall slowly across all thermal channels in their usual lagged order. The lube pump continues after the shaft stops to protect the cooling bearings.

### 4.9 Shutdown
The shaft is at rest. Post-lubrication continues for a defined period, then stops. Residual heat soaks from the rotor into the bearings, so bearing-metal temperature can briefly *rise* after rotation ceases even though the machine is off — an expected effect that should not be mistaken for a developing fault.

---

## 5. Relationships Between Variables

This section describes how the channels move in relation to one another. These are tendencies and timings, not equations. They are the connective tissue that lets several ordinary readings, taken together, support or undermine a hypothesis.

### 5.1 Load, current and the front of the machine
When the loop calls for more throughput, the controller opens the IGVs; the machine absorbs more aerodynamic work, and current rises in step. Current and IGV position normally move in the same direction during a load change. When current rises while IGV position does not — or when the IGVs open and current does not follow — the simple load story is incomplete and something else is acting.

### 5.2 Load and temperature, with a delay
Compression heat takes time to appear in the metal. After a load increase, discharge temperature, then bearing-metal temperature, then oil temperature tend to rise over the following minutes, not immediately. A temperature that jumps at the same instant as a load change is moving faster than the machine's thermal inertia allows and is suspect; a temperature that climbs gently for several minutes after the change is behaving normally.

### 5.3 The two thermal channels as a pair
Bearing-metal temperature and oil-supply temperature must be read together. When both rise together, the cause is usually upstream — warm or restricted coolant raising the whole thermal floor. When bearing temperature rises while oil-supply temperature stays put, the heat is being generated at the bearing itself. The split between these two channels is one of the most reliable ways to separate a cooling problem from a bearing problem, even though neither channel alone can do it.

### 5.4 Suction conditions and aerodynamic margin
Suction pressure and temperature together set vapor density, and density sets how much mass the machine moves at a given speed and vane position. When suction pressure falls or suction temperature rises, the vapor thins, delivered flow drops, and the operating point drifts toward surge — so the controller opens IGVs or speed to compensate. A machine that suddenly needs more IGV opening to hold the same discharge pressure may not be degrading at all; it may simply be digesting thinner suction vapor.

### 5.5 Vibration, speed and rotor condition
Vibration must always be interpreted against speed, because speed sets the frequency of rotational effects. Synchronous vibration that grows while everything else holds steady points toward a change in the rotor's balance — deposits, erosion, or a loosened part. Sub-synchronous vibration that appears as oil temperature rises or oil pressure falls points instead toward the oil film in the bearings. The same overall vibration number means different things depending on which frequencies carry it and what the lube channels are doing at the same time.

### 5.6 Axial position and the stage balance
The net thrust on the rotor reflects how the stages share the work. When the inter-stage pressure split shifts, axial position usually drifts with it. A slow axial creep accompanied by a changing pressure split tells a consistent story about the aerodynamics; a slow axial creep with an unchanged pressure split points more toward the thrust bearing itself.

### 5.7 The lube system as a hub
Because the oil feeds the bearings *and* the IGV actuator, oil-system problems radiate outward. Thinning or low-pressure oil can show up as sluggish or drifting IGVs, as warmer bearings, and as changed vibration, all at once. When several mechanically unrelated channels deteriorate together, the lube system is often the common cause linking them.

### 5.8 Seal gas, oil and bearings
A weakening seal-gas differential lets process vapor track along the shaft into the bearing housing. The first evidence is frequently not in the seal channel but in the oil — contamination, changed temperature behavior — and then in the bearings. A seal problem read purely as a seal-pressure number understates how far its effects reach.

### 5.9 Recycle and the deceptive flow picture
When the recycle valve is open, warm discharge vapor returns to suction. Suction temperature rises, the machine appears to be working (current and pressure are up) while net delivered flow is low, and the operating point looks busier than the plant is actually demanding. Any interpretation of flow, current or suction temperature must account for whether recycle is active.

### 5.10 What the controller's effort reveals
The controlled variables — discharge pressure above all — tend to stay near setpoint until the machine can no longer hold them. Long before that point, the *effort* the controller spends shows up in the manipulated variables: IGV opening, speed, recycle position. A machine quietly losing capability often shows a steady, healthy discharge pressure achieved at the cost of ever-wider IGVs or higher speed. The manipulated variables lead; the controlled variable lags.

---

## 6. Expected Events

Not every deviation is a fault. The HR-7 produces a range of transient and benign behaviors that are part of normal operation. Treating these as failures generates false alarms and erodes trust in the real ones.

### 6.1 Small coordinated oscillations
A machine actively holding a setpoint is never perfectly flat. Discharge pressure, IGV position and current show small, correlated ripples as the control loop works. These oscillations are coordinated and modest; their presence is a sign of a live, healthy control loop, not of instability.

### 6.2 Transient spikes during transitions
Startup, load steps and mode changes produce short-lived excursions: a current surge on acceleration, a vibration peak as the shaft passes a natural frequency, a brief pressure overshoot when the IGVs move. These are bounded in time and repeatable from one transition to the next. Their defining quality is that they resolve on their own within the transition.

### 6.3 Settling periods
After any change, the machine needs minutes to reach new steady values, and the thermal channels are the slowest to settle. Readings taken during a settling period reflect a machine in motion, not a machine in trouble. Judging a settling value as if it were a steady value is a frequent misinterpretation.

### 6.4 Slow thermal drift through the day
Ambient conditions and coolant-supply temperature drift over hours, and the machine's thermal channels drift gently with them. A slow, shared warming or cooling across the temperature channels that tracks the environment is expected and does not indicate degradation.

### 6.5 Behavior after maintenance
Immediately after maintenance the machine often behaves slightly differently before it re-stabilizes: fresh oil runs cooler and changes the bearing thermal picture, re-seated vanes may show a small offset between commanded and actual position until they bed in, and newly cleaned flow surfaces can shift the aerodynamic operating point. These post-maintenance signatures are temporary and improve over the first hours or days of running. Read against pre-maintenance values without accounting for the work done, they can look like new faults.

### 6.6 Aging within a maintenance interval
Across weeks of continuous running, a slow, monotonic drift is normal: a gentle rise in vibration and discharge temperature as a thin deposit builds on the flow surfaces, a gradual climb in oil temperature as the oil ages and filters load. This expected aging is smooth and slow. It becomes interesting only when its rate changes or when channels that should drift together stop doing so.

---

## 7. Failure Modes

The conditions below describe how the HR-7 degrades. None of them moves a single channel in isolation. Each produces a *coordinated pattern* across several instruments, develops over a characteristic time, and leaves some channels conspicuously unaffected. The "low-affected" channels are given because what *stays normal* is often as diagnostic as what changes. These descriptions are written to support interpretation, not to be matched mechanically; real episodes are partial, noisy, and overlap with the ambiguities in Section 8.

### 7.1 Impeller fouling / deposit buildup
**Probable cause.** Condensable heavies in Medium V-7 deposit a thin film on the axial and centrifugal flow surfaces over weeks of running, gradually altering the blade and impeller geometry.
**Typical evolution.** Very slow — weeks. Efficiency falls gently, so the machine needs progressively more IGV opening and slightly more current to hold the same discharge pressure. The temperature rise across the machine grows for a given lift. A film that builds unevenly also unbalances the rotor, so synchronous vibration creeps up in parallel.
**Most affected.** IGV opening required to hold setpoint, discharge-temperature rise, current at a given operating point, synchronous radial vibration.
**Least affected.** Lube-oil pressure, oil-supply temperature, axial position (early on), seal-gas pressure.
**Indirect symptoms.** The inter-stage pressure split shifts as one section fouls faster than another.
**Difficulty of identification.** High in the short term, low over time. On any single day the change is within the noise; the signature only becomes clear as a slow, coordinated, monotonic trend over weeks. Easily confused with normal aging (it *is* aging, until its rate becomes excessive) and with early bearing wear, which also raises vibration.

### 7.2 Journal-bearing wear / babbitt degradation
**Probable cause.** Mechanical wear, marginal lubrication, or contamination gradually degrades a journal bearing surface.
**Typical evolution.** Days to weeks. Bearing-metal temperature at that bearing climbs while oil-supply temperature stays normal — heat generated locally, not delivered. As clearance opens up, the oil film changes character and vibration rises, often with sub-synchronous content rather than pure synchronous. The rotor may settle slightly, nudging axial position.
**Most affected.** Bearing-metal temperature (localized), radial vibration character at the affected bearing, eventually axial position.
**Least affected.** Oil-supply temperature, discharge pressure, suction conditions, current (until late).
**Indirect symptoms.** Slightly increased oil consumption or reservoir-level change if wear debris loads the filters.
**Difficulty of identification.** Moderate. The tell is the *divergence* between bearing-metal and oil-supply temperature combined with a change in vibration frequency content. Confusable with fouling (shared rising vibration) and with cooling problems (shared rising bearing temperature) — but those move oil temperature too, and this does not.

### 7.3 Lube-oil degradation or contamination
**Probable cause.** Oil oxidizes with age, absorbs moisture, or is contaminated by process vapor leaking past a weakening seal. Its viscosity and film-forming ability fall.
**Typical evolution.** Slow if from aging, faster if from seal ingress. Thinner oil gives weaker films, so multiple bearings warm together and vibration changes broadly rather than at one location. Oil-supply pressure may sag as viscosity drops. Because the same oil drives the IGV actuator, the vanes can become sluggish, showing a lag between commanded and actual position.
**Most affected.** Oil-supply pressure (gentle decline), multiple bearing-metal temperatures together, IGV command-vs-actual lag, vibration broadly.
**Least affected.** Suction/discharge pressures (until the machine can no longer hold them), coolant flow.
**Indirect symptoms.** Sluggish or drifting IGV response is a hallmark, because it ties a mechanical-sounding symptom to the oil.
**Difficulty of identification.** Moderate to high. It mimics several mechanical faults at once *because* it undermines several mechanical systems at once. The breadth of the pattern — many bearings plus the actuator — is itself the clue; a localized fault would not touch the IGVs.

### 7.4 Coolant-side restriction or loss of cooling
**Probable cause.** Fouling, partial blockage, or reduced coolant supply lowers heat removal at the lube-oil cooler and the inter-stage jacket.
**Typical evolution.** Slow thermal wave over tens of minutes. Oil-supply temperature rises first, then bearing-metal temperatures follow because the oil arrives warm, then discharge temperature drifts up. Coolant flow reads low or coolant return runs hotter. Crucially, the rise is *shared and ordered*, propagating from the cooling side outward.
**Most affected.** Oil-supply temperature, then bearing-metal temperatures together, coolant flow/return temperature.
**Least affected.** Vibration, axial position, pressures, current, IGV position.
**Indirect symptoms.** None mechanical — the absence of any vibration or pressure change while temperatures rise broadly is itself the signature.
**Difficulty of identification.** Moderate. The discriminator from bearing wear is that *oil-supply temperature leads and bearing temperature follows*, and that the mechanical channels stay clean. Can be missed early because each individual temperature is still in band while all are quietly creeping.

### 7.5 Aerodynamic instability (surge / incipient surge)
**Probable cause.** Throughput falls below the stable flow limit — from low loop demand, thinning suction vapor, or fouling that shrinks the stable range — and flow through the stages becomes unsteady.
**Typical evolution.** Can be slow-approaching or abrupt. As margin erodes, the recycle valve opens to compensate and suction temperature creeps up from returning vapor. If margin is lost, pressures and current oscillate together at low frequency, vibration pulses in sympathy, and axial position jitters as thrust reverses cyclically. Incipient surge is a rhythmic, whole-machine pulsation rather than a steady offset.
**Most affected.** Discharge/suction pressure (low-frequency oscillation), current (oscillating with pressure), recycle-valve position, axial position (jitter), suction temperature.
**Least affected.** Oil-supply pressure, oil and bearing steady temperatures (the average, not the ripple).
**Indirect symptoms.** The controller's behavior — a recycle valve that opens and will not close — is direct evidence that the control system perceives instability.
**Difficulty of identification.** Low when fully developed (the rhythmic, coordinated pulsation is distinctive), higher at the incipient stage, where it looks like the machine merely operating with thin margin in turndown.

### 7.6 Coupling / drive-train misalignment or imbalance
**Probable cause.** Although the magnetic coupling is contact-free, residual misalignment, a magnetic-coupling fault, or rotor imbalance can impose periodic forces on the shaft.
**Typical evolution.** Often appears or steps after maintenance, or develops slowly with wear. Vibration rises with a characteristic frequency relationship to shaft speed (synchronous for imbalance, often with a distinct directional pattern for misalignment). Bearing temperatures may rise modestly from the extra load on the bearings, but the process side stays largely normal.
**Most affected.** Radial vibration (specific frequency signature, often directional), modest bearing-metal temperature rise.
**Least affected.** Pressures, current, suction/discharge temperatures, IGV position, oil pressure.
**Indirect symptoms.** A vibration change that appears immediately after a maintenance event points toward alignment work as the trigger.
**Difficulty of identification.** Moderate. Shares "rising vibration" with fouling and bearing wear; the discriminators are the frequency signature, the directionality, the near-total calm on the process side, and the timing relative to maintenance.

### 7.7 Seal-gas system weakening
**Probable cause.** Loss of seal-gas supply pressure or wear of the shaft seals lowers the barrier that keeps process vapor out of the bearing housing.
**Typical evolution.** Gradual. The seal-gas differential falls. Process vapor migrates into the oil, so the first *consequential* symptoms appear in the lube system — oil contamination, shifting oil temperature behavior, and eventually warmer or rougher bearings — rather than in the seal channel alone.
**Most affected.** Seal-gas differential, then oil condition/temperature, then bearing behavior.
**Least affected.** Suction/discharge pressures, current, IGV position, coolant flow.
**Indirect symptoms.** It can masquerade as lube degradation (7.3) because it *produces* lube degradation; the seal-gas channel is what distinguishes cause from effect.
**Difficulty of identification.** Moderate to high, because its downstream effects are louder than its direct one. Engineers who read only the lube channels may correctly see "bad oil" and miss why the oil went bad.

### 7.8 IGV hydraulic-actuator malfunction
**Probable cause.** A fault in the IGV actuator, its control valve, or its oil feed prevents the vanes from reaching or holding their commanded position.
**Typical evolution.** Can be sudden (sticking, a control-valve fault) or gradual (sluggishness from poor oil). The defining feature is a divergence between *commanded* and *actual* IGV position. Because the vanes set capacity, the process side reacts: if the vanes lag closed, discharge pressure sags and the controller compensates with speed; if they hover open, the machine may push toward surge and the recycle valve responds.
**Most affected.** IGV command-vs-actual gap, then discharge pressure and/or recycle-valve position, then speed as the controller compensates.
**Least affected.** Bearing-metal temperature, vibration, axial position (early on).
**Indirect symptoms.** A control loop spending unusual effort (speed, recycle) to achieve an ordinary result, with the IGV divergence as the upstream cause.
**Difficulty of identification.** Low *if* both commanded and actual IGV are examined, high if only one is. The fault hides easily when an engineer assumes the vanes are wherever they were commanded.

### 7.9 How faults unfold in time (staging)
None of the conditions above appears fully formed. Each passes through stages, and a fault caught early looks almost nothing like the same fault caught late — which is why a single snapshot, with no sense of where the machine sits in the progression, is so often inconclusive. The general pattern is that a degradation expresses itself in *one channel first* and recruits others in a characteristic order over time, with the slow thermal channels almost always trailing the faster mechanical and aerodynamic ones.

Impeller fouling is the clearest example. In its first phase, over the early part of an interval, the only trace is a gentle efficiency loss: the vanes open a little wider and current rises slightly to hold the same lift, while vibration and all temperatures stay flat. Only as the deposit thickens and becomes uneven does a balance effect emerge, and synchronous vibration begins to climb. The discharge-temperature rise — the heat penalty of the lost efficiency — is the last to become visible, because it must work through the machine's thermal inertia. An engineer who sees only "slightly wide vanes" and an engineer who sees "wide vanes plus high vibration plus a warm discharge" may be looking at the *same fault* months apart.

Bearing degradation stages differently: a localized metal-temperature rise comes first, the change in vibration character follows as clearances open, and the axial settle comes later still. Cooling loss propagates as the slow thermal wave already described, oil temperature leading and the rest trailing over tens of minutes. Seal weakening is slowest of all, the differential sagging for days before its consequences reach the oil and then the bearings.

These sequences are tendencies, not schedules. The useful discipline is not to memorize how many hours a stage takes — that varies with duty, suction quality and oil condition — but to recognize *which stage* a pattern represents, because the stage determines both how urgent the situation is and how much of the eventual signature is still missing. A fault read at an early stage will, by definition, show an incomplete pattern; the absence of the later channels is evidence of *early progression*, not evidence against the fault.

### 7.10 Interactions and cascades between failure modes
The conditions in 7.1–7.8 are described in isolation for clarity, but on a real machine they rarely stay isolated. One degradation routinely creates the conditions for another, so an aging unit tends to present a *primary* fault wrapped in the *secondary* effects it has provoked. The diagnostic task then includes separating root from consequence, and the loudest channel is frequently not the root.

Several couplings recur. Fouling that unbalances the rotor raises the cyclic load the journal bearings must carry, so prolonged heavy fouling tends to *accelerate* bearing wear — a vibration problem that quietly becomes a bearing problem. A weakening seal lets process vapor into the oil, and that contaminated oil then degrades films across *all* the bearings and slows the IGV actuator, so a seal fault matures into something that looks, downstream, like general lube degradation. Cooling loss warms the oil, and persistently warm oil runs thinner and ages faster, weakening bearing films and making bearing distress more likely — a thermal problem seeding a mechanical one. Lube degradation that makes the vanes sluggish lets the operating point drift, which can push the machine into thinner aerodynamic margin and more frequent recycle, adding thermal and mechanical cycling on top of the original oil problem.

Two consequences follow for interpretation. First, when several channels deteriorate together, the question is not only *which* faults are present but *which one came first and drove the others* — and that ordering is usually visible only in the trend, not in a snapshot. Second, the compounding is exactly what makes a badly overdue machine (Section 9.4) so hard to read: postponed service lets two or three of these couplings run at once, producing a broad, dramatic-looking pattern that is really the sum of ordinary degradations feeding each other rather than a single severe fault.

---

## 8. Ambiguities

A central feature of this machine is that distinct faults can present with overlapping evidence, especially early and especially when only part of the data is in view. Recognizing when the evidence is genuinely insufficient is as important as recognizing a fault. The following are the recurring confusions on the HR-7.

### 8.1 Rising vibration: fouling vs. bearing wear vs. misalignment
All three raise overall vibration. They are separated only by secondary evidence: fouling adds a slow, weeks-long rise in IGV-to-hold and discharge-temperature rise; bearing wear adds a localized bearing-temperature climb with oil temperature normal and shifts vibration toward sub-synchronous content; misalignment shows a distinct frequency signature and directionality with the process side calm, often timed to maintenance. With only an overall vibration number and no frequency content, no thermal split, and no trend, these three cannot be reliably distinguished, and saying so is the correct conclusion.

### 8.2 Warmer bearings: bearing wear vs. cooling loss vs. seal ingress
A hot bearing has at least three roads to it. Bearing wear generates heat locally (oil-supply temperature stays normal). Cooling loss delivers heat (oil-supply temperature leads, several channels rise in order). Seal ingress contaminates the oil first (seal-gas differential is falling). The single channel "bearing temperature" cannot choose among them; only its relationship to oil-supply temperature, coolant flow and seal-gas differential resolves it — and if those corroborating channels are unavailable or also drifting, the case is open.

### 8.3 Thinning margin: real surge approach vs. turndown vs. thin suction
A machine drifting toward surge, a machine simply operating deep in economy mode, and a machine fed unusually thin suction vapor can all show wide IGVs, an open recycle valve and rising suction temperature. Distinguishing "the machine is failing" from "the machine is correctly handling low demand or poor suction" requires knowing the loop's actual demand and the suction density — without that context the same readings support opposite conclusions.

### 8.4 Sluggish or drifting IGVs: actuator fault vs. lube degradation
Because the oil drives the actuator, weak vanes can come from a fault *in* the actuator or from oil that is too thin to drive it. The discriminator is whether the trouble is confined to the IGVs (actuator) or accompanied by broad bearing warming and oil-pressure sag (lube). If only the IGVs are examined, the two are indistinguishable.

### 8.5 A lone channel moving: real change vs. instrument fault
Any of the faults above leaves a coordinated, multi-channel trace. A single channel that moves while every physically related channel stays flat is at least as likely to be an instrument problem as a process one. Resisting the urge to build a mechanical story around one unsupported reading is one of the most valuable habits on this machine.

### 8.6 The role of insufficient evidence
For many real snapshots the honest answer is that more than one hypothesis remains alive and the data on hand cannot separate them. The correct response in those cases is to name the surviving hypotheses, state what *additional* evidence — a frequency breakdown, a second thermal channel, the loop demand, a trend over time — would discriminate them, and decline to commit further. A confident single diagnosis from ambiguous evidence is an error, not a virtue.

### 8.7 One fault, or a cascade?
Because faults induce one another (Section 7.10), a machine showing broad deterioration poses a question that a snapshot often cannot settle: is this a single root cause that has cascaded into its neighbors, or several independent faults arriving together? A weakening seal that has spoiled the oil and a genuinely aged oil charge can present almost identically once the downstream bearings are involved; the seal-gas differential separates them only if it is read, and only if it is read *as a trend* — a low-but-steady differential argues differently from one that has been falling for days. The same difficulty surrounds fouling-plus-bearing-wear: a snapshot shows both, but only the order in which they appeared reveals whether the fouling drove the wear or the two are unrelated. When the evidence is a single point in time, the correct stance is to report the coexisting conditions, identify which one *could* be the root, and state plainly that establishing cause versus consequence requires seeing which channel moved first.

---

## 9. Maintenance History and Wear

The condition of an HR-7 cannot be read from its instruments alone; it must be read against where the machine sits in its maintenance life. The same reading means different things on a freshly serviced machine and on one near the end of its interval.

### 9.1 Expected wear over an interval
Across a normal running interval the machine drifts predictably: a thin deposit accumulates on the flow surfaces (slowly raising vibration, discharge-temperature rise and IGV-to-hold), the oil ages and its filters load (slowly raising oil temperature and lowering oil pressure), and bearing surfaces wear at a slow, benign rate. This drift is smooth and shared. Knowing the interval lets an engineer tell ordinary end-of-interval drift from an accelerating fault.

### 9.2 Limited-life components
Several components have bounded service lives and dominate the wear picture: the journal and thrust bearings, the shaft seals, the lube oil and its filters, and the IGV actuator's wearing parts. When one of these approaches the end of its life, the channels it governs begin to drift even though nothing has "failed." Interpreting such drift without knowing the component's age invites mistaking a due-for-service part for a developing fault.

### 9.3 Effects of recent maintenance
Freshly serviced, the machine carries temporary signatures: new oil runs cooler and resets the bearing thermal baseline, re-seated vanes may hold a small command-vs-actual offset until they bed in, cleaned flow surfaces shift the aerodynamic operating point so that less IGV opening is needed than before the work, and re-aligned drive-train work occasionally introduces a small new vibration character. These signatures are expected, are *improvements or transients*, and settle over hours to days. Compared blindly against pre-service data they can look like changes for the worse.

### 9.4 Effects of delayed maintenance
When service is overdue, the slow drifts of Section 9.1 compound and begin to interact: heavily fouled surfaces both reduce efficiency and unbalance the rotor; aged oil thins enough to weaken bearing films and slow the IGVs at the same time; a seal left too long lets enough vapor into the oil to accelerate its decline. Late-interval machines therefore show *several* mild abnormalities at once, which can resemble a single dramatic fault but is really the accumulated, coupled effect of postponed service. The history is what separates the two readings.

---

## 10. Illustrative Cases

The following worked examples show how an engineer reasons from a snapshot — context, readings, and interpretation — to a conclusion that is sometimes a diagnosis and sometimes an explicit statement of uncertainty. Values are representative and should be read relative to the nominal orientation in Section 3 and the active mode. These cases are intended as reasoning exemplars.

### Case A — A normal machine at load
**Operational summary.** Unit in nominal operation, holding discharge setpoint, no recent maintenance, mid-interval.
**Observed values.** N ≈ 11,400 rpm; I ≈ 235 A; P_s ≈ 146 kPa; P_d ≈ 620 kPa; T_s ≈ 38 °C; T_d ≈ 121 °C; V ≈ 2.4 mm/s with small ripple; Z ≈ +12 µm; P_oil ≈ 2.4 bar; T_oil ≈ 51 °C; T_brg ≈ 84 °C; Q_c ≈ 119 L/min; IGV cmd 58 % / act 58 %; RV closed; P_seal ≈ +34 kPa.
**Context.** Loop demand steady for the last hour; ambient stable.
**Engineer's interpretation.** Everything sits in its expected band for this mode, the manipulated variables are modest, the two thermal channels are consistent (bearing warm but oil normal-for-load), IGV command and actual agree, and the small ripple on pressure and current is the normal texture of an active control loop. There is no divergence between any pair of channels that should track together. This is a healthy machine; nothing here calls for a hypothesis of fault.

### Case B — Slow drift over three weeks
**Operational summary.** Same nominal duty, but compared against trend data from three weeks earlier.
**Observed values (now vs. then).** IGV to hold setpoint 64 % vs. 56 %; I ≈ 248 A vs. 233 A at the same speed and discharge pressure; T_d rise ≈ 88 °C vs. 80 °C; synchronous V ≈ 3.1 vs. 2.3 mm/s; oil pressure, oil temperature, bearing temperature, seal gas essentially unchanged.
**Context.** No maintenance in the interval; suction conditions unchanged.
**Engineer's interpretation.** The machine is doing more work (wider vanes, more current, more heat for the same lift) and vibrating slightly more, while the lube and cooling channels stay flat. The pattern is a slow, coordinated efficiency loss with a balance component and no thermal or lube involvement — consistent with gradual impeller fouling. It is not bearing wear (bearing temperature is unmoved) and not cooling (oil temperature is unmoved). The appropriate read is "probable fouling, advancing at a watchable rate," not an urgent fault.

### Case C — Bearing running hot
**Operational summary.** Nominal load, one bearing's metal temperature elevated.
**Observed values.** T_brg at the affected bearing ≈ 102 °C while the opposite bearing ≈ 85 °C; T_oil ≈ 52 °C (normal); coolant flow ≈ 120 L/min (normal); vibration at the hot bearing shifted toward sub-synchronous content and up to ≈ 3.6 mm/s; axial position drifted from +12 to +31 µm over two days; pressures, current and IGV normal.
**Context.** Mid-interval; no recent maintenance.
**Engineer's interpretation.** Heat is being generated locally — the oil arrives at normal temperature and only one bearing is hot — which points away from cooling loss (that would warm the oil and both bearings in order) and away from fouling (which would not localize at a bearing or move axial position). The sub-synchronous vibration shift and the axial creep round out a coherent bearing-degradation picture at that location. The supporting channels are bearing-metal temperature, oil temperature staying normal, vibration character, and axial trend; the conspicuously *normal* oil temperature is doing much of the diagnostic work.

### Case D — Wide vanes and a warm suction
**Operational summary.** Machine holding discharge pressure but with the recycle valve cracked open and suction temperature elevated.
**Observed values.** P_d at setpoint; IGV ≈ 71 %; RV ≈ 18 % open; T_s ≈ 47 °C (up from 38 °C); I and pressures steady, not oscillating; bearings, oil, vibration all normal.
**Context.** Plant throughput has fallen this shift; operators report low downstream demand.
**Engineer's interpretation.** Wide vanes, an open recycle valve and a warm suction together look alarming, but each is explained by low demand: in turndown the controller opens recycle to hold flow through the stages, which returns warm vapor and raises suction temperature, and thinner/warmer suction calls for more IGV. Nothing oscillates, and every mechanical channel is clean. This is the machine correctly handling low demand, not approaching surge as a fault. The decisive context is the known drop in loop demand; without it, the same snapshot would leave surge-approach as a live alternative.

### Case E — Ambiguous: rising vibration, thin data
**Operational summary.** Overnight trend flags a rise in overall vibration; only overall RMS levels are available, with no frequency breakdown and no bearing-temperature trend stored.
**Observed values.** Overall V ≈ 2.2 → 3.4 mm/s over twelve hours; current up slightly; discharge temperature up slightly; oil pressure and the single available oil temperature roughly steady; no spectral data; bearing-metal trend not recorded; no maintenance log entry for the period.
**Context.** Position in interval known (late-mid), suction conditions unknown for the window.
**Engineer's interpretation.** Rising vibration with a small current and discharge-temperature rise is compatible with advancing fouling, but early bearing wear and a developing imbalance cannot be excluded on this evidence. The data needed to separate them — the vibration frequency content, the bearing-metal-vs-oil temperature split, and the suction conditions over the window — is exactly what is missing. The correct conclusion is that vibration is genuinely rising and worth attention, that fouling is the leading hypothesis given the accompanying mild efficiency signs, but that the evidence is insufficient to commit, and that a spectrum and the bearing-thermal trend should be obtained before acting.

### Case F — A single channel out of step
**Operational summary.** Discharge temperature reads alarmingly high; nothing else has changed.
**Observed values.** T_d reads ≈ 158 °C, well above its usual value for this load; T_s, T_oil, T_brg all normal and steady; current, pressures, vibration, IGV, recycle all normal; the discharge-temperature rise appeared as a step, not a climb.
**Context.** Steady nominal operation, no load change, no maintenance.
**Engineer's interpretation.** A genuine thermal event of that size would not leave bearing temperature, oil temperature and the compression work (current, pressures) untouched, and it would build with the machine's thermal inertia rather than step instantly. A single thermal channel jumping while every physically related channel stays flat is the classic signature of an instrument problem, not a process one. The leading hypothesis is a faulty discharge-temperature reading; the supporting evidence is the *absence* of any corroborating change and the physically implausible step. Confirming the sensor before reacting to its value is the right move.

### Case G — Sluggish vanes after fresh service
**Operational summary.** Two hours after a scheduled oil change and seal service, the IGVs show a small lag and offset.
**Observed values.** IGV cmd 60 % / act 57 %, with actual trailing command on moves; oil temperature slightly below normal (fresh, cool oil); oil pressure normal; bearings cool; vibration normal; pressures held at setpoint with marginally more controller effort.
**Context.** Documented maintenance two hours prior; vanes re-seated during the work.
**Engineer's interpretation.** A command-vs-actual IGV gap normally raises an actuator or lube concern, but here the oil is fresh and at normal pressure, the bearings are clean, and the work log shows the vanes were just re-seated. The small offset is the expected bedding-in signature after service, and the cool oil confirms recent maintenance rather than degradation. The history converts an otherwise suspicious reading into an expected post-maintenance transient; the appropriate action is to re-check after the vanes have bedded in rather than to suspect an actuator fault. Had there been no maintenance record, the same reading would properly raise the actuator/lube ambiguity of Section 8.4.

### Case H — A cascade caught mid-progression
**Operational summary.** A machine showing broad, mild deterioration across several subsystems at once, with a week of trend data available.
**Observed values (trend over the week).** Seal-gas differential fell steadily from ≈ +34 kPa to ≈ +13 kPa, the earliest channel to move; oil-supply temperature began creeping up two days later and now sits a few degrees high; both bearing-metal temperatures have since risen together to the low-90s °C; vibration has increased broadly (not at one bearing, no single dominant frequency) over the last two days; IGV shows a small command-vs-actual lag that was not present a week ago; discharge pressure still at setpoint, current and suction conditions normal.
**Context.** Late-mid interval; no maintenance in the window; loop demand steady throughout.
**Engineer's interpretation.** Taken as a snapshot, the broad picture — warm oil, two warm bearings, broad vibration, sluggish vanes — reads like general lube degradation. But the *trend* orders the events: the seal-gas differential moved first, well before any lube symptom, which makes a weakening seal the likely root and the lube symptoms its consequence (process vapor reaching and spoiling the oil, which then warmed the bearings together and slowed the actuator). The breadth of the pattern, rather than pointing to many independent faults, is the expected downstream spread of one upstream failure. The decisive evidence is temporal: had the seal differential been merely low but flat while the oil symptoms led, the reading would flip toward aged oil as the primary, with the seal incidental. Acting on the oil here would treat a symptom; the seal is what to address. Note how little the *snapshot alone* could have settled this — the cause-versus-consequence call lives entirely in which channel moved first.

---

*End of document — VR-HR7-OM Rev. F.*
