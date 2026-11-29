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

Universe selections may be partial. The selected options must be
consistent. Every selected option, including an inherited one, must
satisfy its constraints. An output can be undefined in a valid analysis.
An explicit pin or an artifact citation promises that the result it names
is defined. A checker can then assess its provenance and bytes, even if
no other analysis consumes that result.
[Specification](../docs/specification.md#results)

## Examples

Suppose `stage.plot` uses the decision `stage.palette`. A universe can
omit the palette and still define results that are independent of the
plot. A citation of `stage.plot#baseline` then fails validation if
`baseline` lacks the palette. Supplying it makes the citation valid when
the plot's other dependencies resolve. Before a runner produces the
plot, a provenance check for that result reports a missing record.

## Implementation implications & migration

Remove root reachability from validation and record lookup. Accept
selections for independent outputs and check explicit pins throughout
the validation stack. Check option constraints against each universe's
effective selections. A previously ignored inherited conflict may need
an override. A partial universe that leaves an optional output undefined
needs a selection for that output if a reference asserts it is defined
there or a user wants to produce it. The manifest and record formats
continue to use `spec_version: "0.1.0"`.

## References

- [RFC 0010](0010-analysis-namespaces-and-result-ownership.md) defines producer-local result addresses.
- [Direct nested output case](../conformance/analyses/092-unused-nested-decision/) and [undefined citation case](../conformance/analyses/075-output-named-by-a-case-and-cited/) exercise both sides of the rule.
