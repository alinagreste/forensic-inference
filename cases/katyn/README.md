# Katyń

### Forensic evidence, competing interpretation, and the authority of the dead

## Why Katyń?

In 1943, mass graves containing thousands of Polish officers were publicly
revealed in the Katyń Forest near Smolensk.

The forensic problem appeared straightforward:

**When had these people died, how had they died, and what could their remains
establish about responsibility for the killings?**

The epistemic problem was considerably harder.

The initial investigation took place under Nazi German control. An
International Medical Commission examined the remains and concluded that the
victims had been killed in the spring of 1940, when the territory was under
Soviet control.

After retaking the area, Soviet authorities conducted a competing
investigation and attributed the deaths to German forces in 1941.

Both investigations appealed to bodies, documents, witnesses, medical
expertise, and material evidence.

They reached incompatible conclusions.

Katyń therefore provides a particularly useful case for studying **forensic
inference**: not only what traces were available, but how observations became
interpretations, how interpretations became claims, and why some claims
eventually acquired greater evidentiary authority than others.

## Research Question

> How did investigators transform human remains and associated material traces
> into claims about the chronology, mechanism, and responsibility for the
> Katyń killings?

A second question follows:

> When competing institutions claim scientific authority over the same dead,
> what makes one forensic interpretation more credible than another?

## Analytical Model

This case is being reconstructed using the following sequence:

**trace → observation → interpretation → inference → claim**

For each evidentiary item, I aim to distinguish between:

1. **Trace** — the material or documentary object available for examination.
2. **Observation** — what an investigator directly recorded.
3. **Interpretation** — the meaning assigned to that observation.
4. **Inference** — what the observation was used to reconstruct beyond what
   could be directly seen.
5. **Claim** — the larger historical, medical, or legal conclusion supported
   by that inference.

Where possible, the analysis also records:

- provenance;
- investigator or institution;
- date of examination;
- competing interpretations;
- corroborating evidence;
- uncertainty;
- evidentiary function; and
- later reassessment.

## Evidence Domains

The case currently includes several interacting forms of evidence.

### Human remains

- cranial gunshot trauma;
- wound patterns;
- decomposition and preservation;
- clothing and material associated with the bodies; and
- medicolegal observations relevant to chronology.

### Personal and documentary evidence

- identity documents;
- correspondence;
- diaries and dated papers;
- personal effects; and
- records connecting individuals to Soviet custody.

### Grave context

- arrangement and condition of remains;
- burial environment;
- relationships among bodies and associated objects; and
- evidence used to reconstruct the chronology of burial.

### Testimonial and institutional evidence

- expert testimony;
- witness statements;
- commission reports;
- later archival records; and
- legal treatment of the evidence.

No single category is assumed to establish the historical conclusion by
itself. A central purpose of the project is to examine how different forms of
evidence were made to corroborate, contradict, or depend upon one another.

## Competing Investigations

### 1943 investigation

The German-controlled investigation and International Medical Commission
placed the deaths in the spring of 1940.

The project examines both the material basis of that conclusion and the
problem of institutional credibility created by Nazi sponsorship of the
investigation.

### 1944 Soviet investigation

The Soviet Special Commission attributed the killings to German forces in
1941.

Rather than treating this account merely as the absence of science, the
project examines how scientific and medical language, witnesses, documents,
and physical evidence were assembled into a competing evidentiary claim.

This makes it possible to ask where the investigations actually diverged:

**Did they report different observations?**

**Did they interpret similar observations differently?**

**Did they rely on evidence with different provenance?**

**Or did disagreement arise at several stages simultaneously?**

## Evidence Matrix

The central structured dataset for this case will be:

[`evidence-matrix.csv`](evidence-matrix.csv)

Each row will represent an evidentiary item or evidentiary claim and record
its movement through the inference chain.

Planned fields include:

| Field | Purpose |
|---|---|
| `evidence_id` | Stable identifier |
| `trace_type` | Human remains, document, artifact, grave context, testimony, etc. |
| `trace_description` | Material being examined |
| `source` | Primary source documenting the observation |
| `investigator` | Individual or institution responsible |
| `observation` | What was directly recorded |
| `interpretation` | Meaning assigned to the observation |
| `inference` | Unobserved event/state reconstructed from it |
| `claim_supported` | Larger conclusion the inference was used to support |
| `competing_interpretation` | Alternative interpretation, where applicable |
| `corroboration` | Other evidence supporting or challenging the inference |
| `uncertainty` | Limitations or uncertainty |
| `evidentiary_function` | Identification, chronology, mechanism, attribution, etc. |

The matrix is intended as a research aid rather than a substitute for
historical interpretation.

Its purpose is to make the reasoning between **trace and claim** explicit.

## Current Sources

The source base currently includes:

- the 1943 International Medical Commission findings;
- the 1944 Soviet Special Commission report;
- proceedings of the International Military Tribunal at Nuremberg;
- the 1951–1952 U.S. congressional investigation of the massacre;
- later medicolegal reassessment;
- post-Soviet archival evidence; and
- historical scholarship on the investigations and their political context.

A structured source catalog will be maintained separately as the project
develops.

## Inference Network

![Competing forensic inference chains at Katyń](figures/katyn-inference-network.png)

The graph makes the Katyń inference structure visible across sources,
evidence records, and claims. Nodes represent the case datasets:
sources (`SRC-*`), evidence records (`KAT-*`), and claims (`CLM-*`). Edges
represent the documented relationships in
[`inference-graph.csv`](inference-graph.csv), including documentation,
support, contradiction, interpretation, reassessment, and archival
corroboration. The left-to-right layout separates sources, evidence,
intermediate claims, and attribution. The 1943 chain is above the 1944 Soviet
chain; both connect to the shared execution-style mechanism. Attribution
relationships are shown as contextual rather than as deductions from
chronology alone.

The visualization shows only evidence records with explicit relationships in
`inference-graph.csv`; it is not a complete inventory of
[`evidence-matrix.csv`](evidence-matrix.csv). Exact relationship labels remain
in the CSV while the figure groups them into simpler visual styles. Explicit
node-ID mappings in the build script are visualization metadata for
analytical-context colors, not research evidence. Colors do not represent
credibility or reliability, and the graph does not provide a numerical
evidentiary-strength score.

- [`evidence-matrix.csv`](evidence-matrix.csv)
- [`source-catalog.csv`](source-catalog.csv)
- [`claims.csv`](claims.csv)
- [`inference-graph.csv`](inference-graph.csv)
- [`build_inference_graph.py`](analysis/build_inference_graph.py)

## Current Status

**Stage 1 — evidence reconstruction**

Current work focuses on:

- building the primary-source catalog;
- identifying discrete evidentiary claims;
- separating observations from interpretations and inferences;
- mapping competing interpretations;
- documenting provenance; and
- identifying where multiple evidence streams converge.

The next stage will use the completed evidence matrix to examine patterns in
how forensic authority was constructed and contested.

---

Part of **[The Dead as Witnesses](../../README.md)**.
