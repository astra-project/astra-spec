---
rfc: "0011"
title: Runner target selection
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

Runners choose which local results to produce. A runner can target the
Iris plot directly because its only input is the feature matrix and the
universe already supplies the choices used to produce that matrix. The
plot's recipe runs in the feature extraction folder and its result and
record belong there.

ASTRA uses root outputs, switches and evidence to determine which
decisions a universe uses and which results a provenance check covers.
These are properties of the analysis and can be evaluated before any
runner chooses its targets. [Specification](../docs/specification.md#results)

## Limits of a direct build

A target still needs the inputs and decision selections its recipe
requires. For example, if the plot introduces a new `palette` decision
that no branch from the root uses, setting that key in `baseline`
breaks `UNUSED_DECISION`. Requesting the plot cannot supply the missing
choice. [Case 092](../conformance/analyses/092-unused-nested-decision/)
