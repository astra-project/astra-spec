---
rfc: "0011"
title: Output validity independent of build targets
status: Draft
authors:
  - Francois Lanusse (@EiffL)
created: 2026-11-29
tracking-issue:
superseded-by:
---

## Context

The Iris feature extraction stage declares a plot of the features it
produces. The classification analysis consumes the features, and nothing
at the root reads the plot. A researcher should be able to request
`feature_extraction.feature_plot#baseline` directly, using the same
features and universe selections as the classifier.
[Iris feature extraction](../examples/iris_pipeline/feature_extraction/astra.yaml)

## Proposal

ASTRA defines which results an analysis describes. Runners choose which
of them to produce. An output is defined in a universe if the universe
supplies its decisions and its inputs resolve. A switch follows the case
for its selected option. These rules apply at every depth in a repository.

Every universe selects or inherits one option for every decision used by
a recipe or switch anywhere in the local analysis tree. This includes
stages with no consumers and decisions used only by an unselected switch
alternative. A producer at a pinned revision supplies its own complete
universes. Each selection must satisfy its option constraints.

A switch can still be undefined in a complete universe when the selected
option has no case.
An explicit pin or an artifact citation promises that the result it names
is defined. A checker can then assess its provenance and bytes, even if
no other analysis consumes that result.
[Specification](../docs/specification.md#results)

## Examples

Suppose `stage.plot` uses the decision `stage.palette`, and nothing at the
root consumes the plot. Omitting the palette from `baseline` breaks
`MISSING_DECISION` when validating the analysis. Set it once in `baseline`
and derived universes inherit it. A runner can build just `stage.plot#baseline`.
Until the plot has a provenance record, checking that result reports `missing`.

## Implementation implications & migration

Remove root reachability from validation and record lookup. Accept
selections for independent outputs and check explicit pins throughout
the validation stack. Check option constraints against each universe's
effective selections. A previously ignored inherited conflict may need
an override. Include addressable local stages when collecting required
decisions, even when the root never refers to them. Add any missing choices
to each independent universe or its base. The manifest and record formats
continue to use `spec_version: "0.1.0"`.

## References

- [RFC 0010](0010-analysis-namespaces-and-result-ownership.md) defines producer-local result addresses.
- [Direct nested output case](../conformance/analyses/092-unused-nested-decision/) and [unreferenced nested decision case](../conformance/analyses/155-unreferenced-nested-decision/) exercise direct builds and completeness.
