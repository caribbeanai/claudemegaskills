# The LUCID rules

Each rule is written so that someone other than the explainer can check whether it was followed. "Tool" marks rules that `lucid_extract.py` or `lucid_check.py` carries out; "tool and you" means the tool produces the material and a person or the explaining model makes the comparison.

| Step | Rule | Done by | Evidence that it was followed |
|---|---|---|---|
| Locate | **L1** Confirm with the person who asked which development is meant, before drafting anything. | person | Their confirmation, or a stated assumption at the top of the work |
| | **L2** Pin the repository, commit, toolchain and permitted axioms. | tool | Entries in the source register |
| | **L3** Read the trusted surface (the challenge file and checker configuration) and unfold each statement into the library's own definitions. | tool | `surface.json`, `cards.md` |
| | **L4** Check every count the documentation gives (statements, `sorry`, axioms, files, declarations used) against the files. | tool and you | A table of documented against measured counts; mismatches reported |
| Unfold | **U1** Count lines by folder. | tool | `inventory.json` |
| | **U2** Compute the import closure of the proof's root. | tool | `graph.json` |
| | **U3** Treat static dependency estimates as estimates; prefer the authors' own usage figures or the Lean environment. | you | No reach estimate presented as a dependency graph |
| | **U4** Build a stage map of the argument from the authors' guide and outline. | you | A stage table and one diagram |
| Connect | **C1** Align each trusted statement and each stage with the human sources. | you | Each card and stage names its sources |
| | **C2** Keep a source register: capture date, and whether a model wrote or ran the source. | you | `source-register.csv` |
| | **C3** Quote each source at most once; paraphrase the rest. | you | No source quoted twice |
| | **C4** Cite Lean names exactly (full name and file), and check that every cited name resolves. | tool | `lucid_check.py` reports no unresolved names |
| Interpret | **I1** Fill every statement card. | you | Every card has all four slots, each tagged |
| | **I2** Write the argument in layers: one paragraph, school level, undergraduate, specialist, and one visual map. | you | The layers exist; reading grade falls from specialist to school |
| | **I3** Tag every claim by its evidence: [L] read off the Lean and reported as checked, [O] from a human outline, [N] from the author's own note, [C] computed by the explainer, [I] interpretation. | you | No untagged substantive paragraph |
| | **I4** Recompute every number that can be recomputed. | you | A kept script for each [C] number |
| Disclose | **D1** State how AI was used and that the explanation does not endorse the proof. | you | The statement, in the text |
| | **D2** Audit with fresh reviewers given distinct briefs (mathematics, sources, clarity). | fresh reviewers | Three audit reports |
| | **D3** After every revision, validate with a table that lists every finding and records a decision for each, and search the whole text for every corrected claim. | you | The validation table |
| | **D4** Release the scripts, the source register and the audit record. | you | Files shipped with the explanation |
| | **D5** Test understanding: human experts assess readers at each intended level, on questions written by an AI system independent of the one that wrote the explanation. | human experts, independent AI | A registered protocol and its results |

## Outputs by step

| Step | Outputs |
|---|---|
| Locate | Confirmed object; pinned commit; `surface.json`; `cards.md` (Lean text and unfolded definitions); count-check table |
| Unfold | `inventory.json`; `graph.json`; stage map |
| Connect | Source register; citations that resolve |
| Interpret | Filled cards; layered explanation; tags; recomputation scripts |
| Disclose | Disclosure statement; audit reports; validation table; release bundle; reader-study protocol |

## Where audits found problems

In the study behind this framework, findings from fresh-context audits of one explanation fell under Connect (sources and copying), Interpret (mathematics, overclaims, figures, exposition, style) and Disclose (AI disclosure, packaging). Most were Interpret findings, and the high-severity ones were claims phrased more strongly than their evidence. Category audits of a finished text cannot reach Locate or Unfold: the most expensive error, explaining the wrong development, happened before any draft existed. That is why L1 needs the person.
