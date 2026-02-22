# SimLab Reactor Lab Experiments

## Audience

These experiments are designed for two audiences:

- **University nuclear engineering courses**: Instructors can use the lesson plans and student lab sheets to run structured laboratory sessions accompanying reactor physics, reactor operations, or nuclear engineering survey courses.
- **Self-learners**: Independent learners can follow the student lab sheets at their own pace, using the analysis questions and discussion prompts to deepen their understanding of reactor behavior.

No prior experience with nuclear reactor operation is assumed. Each experiment builds on the concepts introduced in the previous one, progressing from basic startup through transient management to emergency procedures.

## Prerequisites

- **Python 3.10 or later** installed on your system
- **SimLab installed and working** -- see the [Installation and Quick Start](../user/01-installation.md) guide
- **Familiarity with the terminal interface** -- review the [Keyboard Controls Reference](../user/02-controls.md) and [Display Elements Reference](../user/03-display.md) before starting

## Overview

This collection contains **3 experiments** designed to accompany the SimLab PWR simulator. Each experiment has two documents:

- **Instructor Lesson Plan**: Learning objectives, theory background, expected results, discussion prompts, common student difficulties, and an assessment rubric. Intended for the instructor running the lab session.
- **Student Lab Sheet**: Pre-lab questions, step-by-step procedure with data collection points, data recording tables, quantitative analysis questions, and post-lab discussion prompts. Intended for the student to follow during the lab.

The experiments progress in difficulty and build on each other:

1. **Experiment 1** introduces the fundamental startup process -- subcritical multiplication, criticality, and power ascension with temperature feedback.
2. **Experiment 2** introduces transient fission product behavior -- xenon-135 poisoning and the operator skill required to manage power changes.
3. **Experiment 3** introduces emergency procedures -- SCRAM dynamics, decay heat persistence, and cooldown management.

## Table of Contents

### Experiment 1: Cold Startup to Full Power

| Document | Description |
|----------|-------------|
| [Instructor Lesson Plan](lesson-01-startup-to-power.md) | Learning objectives, theory background, expected results, discussion prompts, assessment rubric |
| [Student Lab Sheet](student-01-startup-to-power.md) | Pre-lab questions, 10-step procedure, 5 data tables, analysis questions, post-lab prompts |

### Experiment 2: Xenon Transient and Power Recovery

| Document | Description |
|----------|-------------|
| [Instructor Lesson Plan](lesson-02-xenon-transient.md) | Learning objectives, xenon physics background, expected transient behavior, discussion prompts |
| [Student Lab Sheet](student-02-xenon-transient.md) | Pre-lab questions, procedure, data tables for xenon transient tracking, analysis questions |

### Experiment 3: Emergency Shutdown and Decay Heat

| Document | Description |
|----------|-------------|
| [Instructor Lesson Plan](lesson-03-emergency-shutdown.md) | Learning objectives, SCRAM physics, decay heat background, discussion prompts |
| [Student Lab Sheet](student-03-emergency-shutdown.md) | Pre-lab questions, procedure, data tables for cooldown tracking, analysis questions |

## Cross-Manual References

These experiments draw on material from across the SimLab documentation suite:

| Manual | Relevance |
|--------|-----------|
| [Theory Manual](../theory/README.md) | Full mathematical derivations of the physics behind each experiment (point kinetics, reactivity feedback, subcritical multiplication, xenon dynamics, decay heat, control rod worth) |
| [User Manual](../user/README.md) | Keyboard controls, display elements, operating modes, and step-by-step scenario walkthroughs |
| [Developer Manual](../developer/README.md) | Source code architecture for students interested in the implementation details |

---

*Next: [Experiment 1: Cold Startup to Full Power -- Instructor Lesson Plan](lesson-01-startup-to-power.md)*
