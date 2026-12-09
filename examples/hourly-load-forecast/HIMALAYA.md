# Day-ahead quantiles of hourly electricity load

Himalaya seed `hourly-load-forecast` (format 1) · field: energy · kind: forecast · labels: example

A seed is a proposal. Numbers in it are estimates unless `room.measured` is true; whoever builds the task may change the verifier's details and the reward scale wherever the data or the scoring does not work as written.

## The problem

**Task.** Each day at 10:00, return nine quantiles of the next day's load for each of 24 hours and each zone.

**Description.** A grid operator publishes hourly load by zone. The program sees every record published up to the request time and forecasts the next day's 24 hourly values per zone as quantiles.

**How the program is run and asked.** One program is started once and receives one request per day in date order. It answers before the next request and cannot revise an answer. It never sees a record dated after the request.

**Deliverable.** a program that answers requests

**Compute.** CPU only

## The verifier

**Design.** The verifier replays the requests in date order, stores the program's quantiles, and compares each with the load the operator later published for the same hour and zone. It computes the pinball loss per quantile level, hour, zone and day. Quantiles that cross are sorted before scoring; a missing answer is scored as the plain rule's answer.

**Where the truth comes from.** later observations: the operator's published load for the forecast day

**Repeatable.** exactly: the comparison is deterministic

**One case.** one zone on one day (24 hours, nine quantiles each)

## The reward

**Design.** Mean pinball loss over quantile levels, hours, zones and days, as skill against a published plain rule (the same hour one week earlier with fixed spreads): reward = clip((1 - loss / loss of the plain rule) / 0.5, 0, 1). The plain rule scores 0; half its loss scores 1.

**Metric.** pinball loss

**Objective.** minimise the pinball loss

**Kind.** forecast

**Bound.** bounded

**Direction.** higher

**Components.** working days; weekends and holidays

## The hill

**Why there is room to climb.** The plain rule ignores weather, holidays and the trend within the week; each of them moves both the centre and the width of the distribution.

**Margin.** large

**Measured.** false

## Data

**What it is.** Hourly load by zone as published by a grid operator, with public weather observations.

**Access.** open

**Size.** a few hundred MB

## periods

**practice.** the first five years of the record

**later.** the following year, after a gap of four weeks

## Private (never copy into a task or anything that leaves)

**plan.** Which operator and which weather stations to use is left to the builder.

**risks.** Zone boundaries can change within the record.

## Origin (private)

**mechanism.** note

**set.** examples

**made_at.** 2026-12-05
