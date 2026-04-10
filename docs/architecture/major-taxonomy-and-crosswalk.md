# Major Taxonomy And Crosswalk

## Problem

The launch wedge is `choose major first`, but much of the current architecture still thinks in `role-first` artifacts.

That is a mismatch.

## Core Rule

For launch MVP, the primary recommendation contract should be `major-first`.

That means:
- recommend major clusters first
- use role and labor-market data as downstream evidence
- do not let role-fit become the only central object

## Required Core Artifacts

### `major_taxonomy_entry`

Represents:
- major cluster
- aliases
- optional school/program mapping
- related occupational families

### `major_fit_candidate_list`

Represents:
- ranked major clusters
- component scores
- assumptions
- confidence markers

### `major_to_role_crosswalk`

Represents:
- downstream mapping from major clusters to occupational families or role groups
- not all majors need a one-to-one role mapping

## Relationship To Existing Role Data

Role/occupation data still matters, but as:
- evidence layer
- downstream labor-market context
- later role-exploration support

Not as:
- the primary user-facing recommendation truth for launch MVP

## Practical Recommendation

Use:
- major-first recommendation artifact
- role families as supporting evidence and explanation
- market evidence attached through major-to-role crosswalks

This lets the system answer:
- what major group fits me
- what kinds of work it may connect to later

without pretending a grade-12 user is choosing a final job title right now
