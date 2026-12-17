# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

An individual college student (mahasiswa) managing their own coursework: weekly class
schedules, assignments with deadlines, exams, study targets, and study sessions. The app is
also evaluated as a class assignment, so the person reviewing it includes an instructor.

## Product Purpose

StudyMate is a web app that brings a student's academic activity into one place so they can
see what is due, plan study time, and track progress. Success means the student can run their
week from one calm dashboard and demonstrate a working, well-structured application.

## Positioning

A coursework project: StudyMate exists to demonstrate object-oriented design (encapsulation,
inheritance, polymorphism) through a genuinely usable academic organizer. Its value comes from
pairing a real student workflow with a clean, teachable class architecture.

## Operating Context

- Used by a single student for their own courses and study habits.
- Runs locally with Python, Flask, SQLite, and Jinja2; the database is created on first run.
- Evaluated as an academic deliverable where the code structure is part of the work.
- Interface copy is currently in Bahasa Indonesia.

## Capabilities and Constraints

Confirmed functionality: registration and login with hashed passwords; dashboard with task,
exam, target, today's-schedule, and study-hour summaries; weekly class schedules; assignments
with deadline and priority; exams with date, time, and room; study targets with automatic
progress; study-session logging; a study timer that keeps running across pages and auto-saves;
learning streaks; automatic achievements; automatic task prioritization; a statistics page with
a 7-day chart and completion percentages; mark-complete, reactivate, and delete; responsive
layout.

Technical constraints:

- Keep the class-based architecture that demonstrates encapsulation, inheritance, and
  polymorphism (abstract `Aktivitas` with subclasses, private fields, `@property` accessors).
- Data is stored locally in SQLite; there is no separate database server.

## Brand Commitments

- Existing product name: StudyMate.
- Existing interface copy is in Bahasa Indonesia; preserve that voice unless the user asks to
  change it.

## Evidence on Hand

- `README.md` documents the features, project structure, and the OOP concepts applied.
- Working Flask code in `app.py`, `database.py`, and `models/`.
- No testimonials, customer stories, press, benchmarks, or usage data exist. Future work must
  not invent any.

## Product Principles

1. Keep the OOP structure legible as a teaching artifact; every change should still read as a
   clear example of encapsulation, inheritance, and polymorphism.
2. Put the student's whole academic week in one place and make the next action obvious.
3. Make progress visible and motivating (streaks, achievements, statistics) without adding
   pressure or clutter.
4. Favor low-friction, everyday flows that a single student can use quickly between classes.
