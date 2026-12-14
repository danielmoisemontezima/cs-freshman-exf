#!/usr/bin/env python3
"""Final exam, Software Engineering Fundamentals, in English and French. Single file, Python 3 only.

    python exam_sef_final.py             then students open http://<this computer>:3000
    PORT=8080 python exam_sef_final.py   for another port

Same structure as the midterm, but part B is about programming basics (variables, data types,
if, for, while: questions and two small functions) and UML instead of the C4 model. Part E: reading
short programs and one small function in TDD (letter_grade).

Students pick English or French at the top left of the page, and can switch at any time.

Configuration (environment variables, all optional):
    EXAM_MINUTES   length of the exam, 120 by default.
    TEACHER_KEY    key for /results.csv?key=... and /api/results?key=...; random if not set,
                   printed at startup.

Results go to results.json and open sessions to sessions.json, next to this file.
Student code runs on this machine: classroom use only.
"""
import ast
import csv
import hmac
import html
import importlib
import io
import json
import os
import random
import re
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import textwrap
import threading
import time
import traceback
import unittest
import urllib.parse
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

INDEX_HTML = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Final exam</title>
  <style>
    :root {
      --bg: #f6f6f6; --card: #ffffff; --line: #e5e5e5; --line-strong: #d6d6d6;
      --ink: #111111; --muted: #8a8a8a; --soft: #f2f2f2;
      --green: #1f9d55; --red: #d6453d; --amber: #c27c0e;
      --font: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
      --mono: ui-monospace, "SF Mono", Menlo, Consolas, monospace;
      --radius: 16px;
    }
    @media (prefers-color-scheme: dark) {
      :root { --bg: #141414; --card: #1c1c1c; --line: #2a2a2a; --line-strong: #3a3a3a; --ink: #f2f2f2; --muted: #8c8c8c; --soft: #242424; --green: #34c072; --red: #f0665e; --amber: #e3a33b; }
    }
    * { box-sizing: border-box; }
    html { background: var(--bg); }
    html[lang="fr"] [data-lang="en"], html[lang="en"] [data-lang="fr"] { display: none !important; }
    body { margin: 0; color: var(--ink); background: var(--bg); font: 16px/1.5 var(--font); -webkit-font-smoothing: antialiased; }
    main { max-width: 940px; margin: 0 auto; padding: 24px 24px 96px; }
    .top { display: flex; align-items: flex-start; justify-content: space-between; gap: 16px; }
    .lang { display: inline-flex; border: 1px solid var(--line-strong); border-radius: 10px; overflow: hidden; background: var(--card); margin: 0 0 22px; }
    .lang button { font: 500 14px/1 var(--font); color: var(--muted); background: transparent; border: 0; padding: 9px 14px; cursor: pointer; }
    .lang button + button { border-left: 1px solid var(--line-strong); }
    .lang button.on { background: var(--ink); color: var(--card); }
    .eyebrow { color: var(--muted); font-size: 15px; margin: 0 0 6px; }
    .intro { margin: 0 0 20px; font-weight: 500; }
    .timer { font: 600 18px/1 var(--mono); font-variant-numeric: tabular-nums; background: var(--card); border: 1px solid var(--line); border-radius: 10px; padding: 10px 14px; }
    .timer.warn { color: var(--red); border-color: var(--red); }
    .card { background: var(--card); border: 1px solid var(--line); border-radius: var(--radius); }
    .card-row { display: flex; align-items: center; gap: 16px; padding: 14px 16px; }
    .card-row + .card-body, .card-row + .activity { border-top: 1px solid var(--line); }
    .card-body { padding: 18px 20px 22px; }
    .icon-box { width: 44px; height: 44px; border: 1px solid var(--line); border-radius: 10px; display: grid; place-items: center; color: var(--muted); flex: none; background: var(--card); }
    .icon-box svg { width: 18px; height: 18px; }
    .title { font-weight: 500; font-size: 17px; flex: 1; min-width: 0; }
    .meta { color: var(--muted); font-size: 15px; white-space: nowrap; display: flex; gap: 20px; }
    .btn { font: 500 15px/1 var(--font); color: var(--ink); background: var(--card); border: 1px solid var(--line-strong); border-radius: 10px; padding: 11px 16px; cursor: pointer; white-space: nowrap; }
    .btn:hover:not(:disabled) { background: var(--soft); }
    .btn.dark { background: var(--ink); color: var(--card); border-color: var(--ink); }
    .btn.dark:hover:not(:disabled) { opacity: .9; background: var(--ink); }
    .btn:disabled { opacity: .4; cursor: default; }
    input[type=text], textarea { width: 100%; font: inherit; color: var(--ink); background: var(--card); border: 1px solid var(--line-strong); border-radius: 10px; padding: 12px 14px; }
    input:focus, textarea:focus { outline: none; border-color: var(--ink); }
    /* Editor: a coloured layer behind a textarea with transparent text, same metrics exactly. */
    .editor-wrap { position: relative; }
    .editor-wrap textarea, .editor-wrap .layer {
      font-family: var(--mono); font-size: 14px; line-height: 1.55; tab-size: 4; white-space: pre; word-wrap: normal;
      padding: 12px 14px; border: 1px solid transparent; border-radius: 10px; margin: 0; box-sizing: border-box;
    }
    .editor-wrap textarea { position: relative; z-index: 1; display: block; min-height: 280px; resize: vertical; background: transparent; color: transparent; caret-color: var(--ink); border-color: var(--line-strong); overflow: auto; }
    .editor-wrap textarea::placeholder { color: var(--muted); }
    .editor-wrap textarea:focus { border-color: var(--ink); }
    .editor-wrap textarea[readonly] { caret-color: transparent; }
    .editor-wrap .layer { position: absolute; inset: 0; z-index: 0; overflow: hidden; background: var(--card); color: var(--ink); pointer-events: none; }
    .editor-wrap textarea::selection { background: rgba(60, 120, 220, .28); }
    .tok-k { color: #7c3aed; } .tok-b { color: #0f766e; } .tok-s { color: #1f7a1f; } .tok-n { color: #b45309; }
    .tok-c { color: var(--muted); font-style: italic; } .tok-f { color: #1d4ed8; } .tok-d { color: #9333ea; }
    @media (prefers-color-scheme: dark) {
      .tok-k { color: #c4a5fb; } .tok-b { color: #6fd1c4; } .tok-s { color: #8fd38f; } .tok-n { color: #f0b36b; } .tok-f { color: #8fb8f0; } .tok-d { color: #d3b3fb; }
    }
    code { font-family: var(--mono); font-size: .92em; background: var(--soft); padding: 1px 5px; border-radius: 5px; }
    pre { font-family: var(--mono); font-size: 14px; line-height: 1.55; background: var(--soft); border: 1px solid var(--line); border-radius: 10px; padding: 14px 16px; margin: 0 0 14px; overflow-x: auto; white-space: pre; }
    .connector { position: relative; padding: 14px 0 14px 12px; }
    .connector::before { content: ""; position: absolute; left: 36px; top: 0; bottom: 0; width: 1px; background: var(--line-strong); }
    .chip { position: relative; display: inline-flex; align-items: center; gap: 8px; background: var(--soft); border-radius: 10px; padding: 9px 14px 9px 12px; font-weight: 500; font-size: 15px; z-index: 1; }
    .chip svg { width: 16px; height: 16px; }
    .question { font-size: 17px; line-height: 1.5; margin: 0 0 16px; }
    .options { display: grid; gap: 8px; }
    .option { display: flex; align-items: center; gap: 12px; text-align: left; width: 100%; font: inherit; color: var(--ink); background: var(--card); border: 1px solid var(--line); border-radius: 10px; padding: 12px 14px; cursor: pointer; }
    .option:hover { background: var(--soft); }
    .option .dot { width: 18px; height: 18px; border-radius: 50%; border: 1.5px solid var(--line-strong); flex: none; display: grid; place-items: center; }
    .option .dot svg { width: 10px; height: 10px; display: none; }
    .option.selected { border-color: var(--ink); }
    .option.selected .dot { background: var(--ink); border-color: var(--ink); color: var(--card); }
    .option.selected .dot svg { display: block; }
    .option .tag { color: var(--muted); font-size: 13px; width: 1.2em; }
    .actions { display: flex; align-items: center; gap: 14px; margin-top: 18px; flex-wrap: wrap; }
    .actions .spacer { flex: 1; }
    .busy { color: var(--muted); font-size: 15px; }
    .error { color: var(--red); margin-top: 12px; font-size: 15px; }
    .rules { list-style: none; margin: 16px 0 0; padding: 0; font-size: 15px; }
    .rules li { display: flex; justify-content: space-between; gap: 16px; padding: 9px 0; border-bottom: 1px solid var(--line); }
    .rules .muted { color: var(--muted); white-space: nowrap; }
    .note { color: var(--muted); font-size: 14px; margin: 14px 0 0; }
    /* Question navigation */
    .nav { display: flex; flex-wrap: wrap; gap: 8px 16px; margin: 0 0 14px; }
    .nav .group { display: flex; flex-wrap: wrap; align-items: center; gap: 4px; }
    .nav .letter { color: var(--muted); font-size: 13px; font-weight: 600; margin-right: 4px; }
    .nav button { width: 32px; height: 32px; border-radius: 8px; border: 1px solid var(--line-strong); background: var(--card); color: var(--ink); font: 500 13px/1 var(--font); cursor: pointer; }
    .nav button.done { border-color: var(--green); color: var(--green); }
    .nav button.part { border-color: var(--amber); border-style: dashed; color: var(--amber); }
    .nav button.current { background: var(--ink); border-color: var(--ink); color: var(--card); }
    /* C4 figures */
    .figure { border: 1px solid var(--line); border-radius: 10px; background: var(--card); padding: 10px 12px; margin: 0 0 16px; }
    .figure .fig-bar { display: flex; justify-content: space-between; align-items: center; gap: 12px; margin: 0 0 6px; color: var(--muted); font-size: 14px; }
    .figure .fig-bar .btn { padding: 7px 12px; font-size: 14px; }
    .figure svg { display: block; width: 100%; height: auto; }
    .figure.zoom { position: fixed; inset: 0; z-index: 50; margin: 0; border-radius: 0; overflow: auto; padding: 16px 20px; }
    .legend { display: flex; flex-wrap: wrap; gap: 6px 16px; margin-top: 8px; color: var(--muted); font-size: 13px; }
    .legend i { display: inline-block; width: 12px; height: 12px; border-radius: 3px; margin-right: 6px; vertical-align: -1px; }
    .c4 text { font-family: var(--font); }
    .c4 .n-name { font-size: 20px; font-weight: 700; fill: #ffffff; }
    .c4 .n-type { font-size: 14px; fill: #ffffff; opacity: .85; }
    .c4 .n-desc { font-size: 15px; fill: #ffffff; }
    .c4 .edge { stroke: var(--muted); stroke-width: 1.8; stroke-dasharray: 7 5; fill: none; }
    .c4 .arrow { fill: var(--muted); }
    .c4 .lbl-bg { fill: var(--card); }
    .c4 .lbl { font-size: 15px; fill: var(--ink); }
    .c4 .lbl-tech { font-size: 13px; fill: var(--muted); }
    .c4 .boundary { fill: none; stroke: var(--muted); stroke-width: 1.6; stroke-dasharray: 10 6; }
    .c4 .b-name { font-size: 18px; font-weight: 700; fill: var(--ink); }
    .c4 .b-type { font-size: 14px; fill: var(--muted); }
    /* TDD */
    .code-head { display: flex; justify-content: space-between; align-items: center; gap: 12px; margin: 20px 0 8px; font-weight: 500; }
    .attempts { display: grid; gap: 10px; margin-top: 14px; }
    .attempt { border: 1px solid var(--line); border-radius: 10px; padding: 10px 14px; }
    .attempt-head { display: flex; align-items: center; gap: 10px; font-weight: 500; }
    .attempt-head svg { width: 20px; height: 20px; flex: none; }
    .attempt .step { font-size: 14px; padding: 5px 0; align-items: flex-start; }
    .attempt .step .state svg { width: 18px; height: 18px; }
    .msg { display: block; color: var(--muted); font-family: var(--mono); font-size: 13px; white-space: pre-wrap; word-break: break-word; }
    .hint { display: block; color: var(--muted); font-size: 13px; }
    .attempt .sub-head { color: var(--muted); font-size: 14px; margin: 10px 0 2px; }
    /* Result */
    .activity { padding: 12px 20px 10px; }
    .activity-head { color: var(--muted); font-size: 15px; padding: 4px 0 8px; }
    .steps { list-style: none; margin: 0; padding: 0; }
    .step { display: flex; align-items: center; gap: 14px; padding: 9px 0; font-size: 16px; }
    .step .state { width: 22px; height: 22px; flex: none; display: grid; place-items: center; }
    .step .state svg { width: 22px; height: 22px; }
    .step .label { flex: 1; min-width: 0; }
    .step .sub { color: var(--muted); margin-left: 8px; }
    .ok { color: var(--green); } .ko { color: var(--red); } .half { color: var(--amber); }
    .hidden { display: none !important; }
    .score { font-weight: 600; color: var(--ink); }
    .stack > * + * { margin-top: 18px; }
    @media (max-width: 560px) {
      main { padding: 16px 16px 64px; }
      .card-body, .activity { padding-left: 14px; padding-right: 14px; }
      .card-row { flex-wrap: wrap; }
      .meta { gap: 12px; font-size: 14px; }
      .rules li { flex-direction: column; gap: 2px; }
    }
  </style>
</head>
<body>
<main>
  <div class="top">
    <div>
      <div class="lang" role="group" aria-label="Language / Langue">
        <button type="button" data-set-lang="en">English</button>
        <button type="button" data-set-lang="fr">Français</button>
      </div>
      <p class="eyebrow" data-i18n="course"></p>
      <p class="intro" data-i18n="exam"></p>
    </div>
    <span id="timer" class="timer hidden"></span>
  </div>

  <div class="stack">
    <!-- Card 1: the student -->
    <section id="start" class="card">
      <div class="card-row">
        <div class="icon-box" aria-hidden="true">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M20 21a8 8 0 0 0-16 0"/><circle cx="12" cy="8" r="4"/></svg>
        </div>
        <div class="title" data-i18n="enterName"></div>
        <button id="begin" class="btn dark" data-i18n="start" disabled></button>
      </div>
      <div class="card-body">
        <input id="name" type="text" autocomplete="off" data-i18n-ph="namePh">
        <ul class="rules">__RULES__</ul>
        <p class="note" data-i18n="note"></p>
        <p id="start-error" class="error hidden"></p>
      </div>
    </section>

    <!-- Card 2: the questions -->
    <section id="quiz" class="hidden">
      <div class="connector">
        <span class="chip">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M13 2 3 14h9l-1 8 10-12h-9l1-8z"/></svg>
          <span id="who"></span>
        </span>
      </div>
      <nav id="nav" class="nav"></nav>
      <div class="card">
        <div class="card-row">
          <div class="title" id="head-title"></div>
          <div class="meta"><span id="counter"></span></div>
        </div>
        <div class="card-body">
          <p id="part" class="eyebrow"></p>
          <p id="question" class="question"></p>
          <div id="body"></div>
          <div class="actions">
            <button id="back" class="btn" data-i18n="back"></button>
            <button id="next" class="btn dark" data-i18n="next"></button>
            <span class="spacer"></span>
            <span id="busy" class="busy hidden" data-i18n="grading"></span>
            <button id="submit" class="btn" data-i18n="submit"></button>
          </div>
          <p id="quiz-error" class="error hidden"></p>
        </div>
      </div>
    </section>

    <!-- Card 3: the result -->
    <section id="done" class="card hidden">
      <div class="card-row">
        <div class="state" id="done-state" aria-hidden="true"></div>
        <div class="title" id="done-title"></div>
        <div class="meta"><span class="score" id="score"></span></div>
        <button id="finish" class="btn" data-i18n="finish"></button>
      </div>
      <div class="activity">
        <div class="activity-head" data-i18n="details"></div>
        <ul class="steps" id="details"></ul>
      </div>
    </section>
  </div>
</main>

<script>
  const MINUTES = __MINUTES__;
  const I18N = {
    en: {
      course: "Software Engineering Fundamentals",
      exam: "Final exam · {m} minutes",
      enterName: "Enter your first and last name",
      start: "Start the exam",
      namePh: "First Last",
      note: "The timer starts when you press **Start** and keeps running if you close the page; type the same name to come back. Your answers are saved as you go. You can move freely between questions with the numbered buttons, and change the language at any time. When the time is up, the exam is submitted automatically.",
      timeLeft: "Time left",
      back: "Back", next: "Next", grading: "Grading…", submit: "Submit the exam", finish: "Finish", details: "Details",
      counter: "Question {n} of {t}", part: "Part {p} · {title}", qn: "Question {n}", partShort: "Part {p}",
      kind_choice: "Multiple choice", kind_tdd: "TDD · make the test pass", kind_unit: "Unit tests · write the tests",
      enlarge: "Enlarge", close: "Close",
      lg_person: "Person", lg_system: "Software system in scope", lg_container: "Container", lg_external: "External software system", lg_arrow: "Dashed arrow: relationship, [technology]",
      testFirst: "The test, written first. It is the specification:", yourCode: "Your code, saved as {file}:",
      run: "Run the tests", running: "Running the tests…", left: "{n} of {t} attempts left", passedOn: "Passed on attempt {n}.",
      noLeft: "No attempts left.", nextIn: " Next question in 3 seconds…", attempt: "Attempt {i}: {ok} of {t} tests passed",
      fnGiven: "The function to test, saved as {file}:", yourTests: "Your tests, saved as {file}:", fullOn: "Full marks on attempt {n}.",
      attemptUnit: "Attempt {i}: {points} of {max} points", ownTests: "Your tests on the function: {ok} of {t} pass",
      fewTests: "Write at least 3 test methods to earn the point for your tests.",
      noBugs: "Your tests must all pass on the function before they run against the hidden bugs.",
      bugs: "Hidden bugs caught: {n} of {t}", bugCaught: "caught", bugMissed: "not caught",
      confirmMissing: "{n} question(s) are not finished. Submit anyway? You will not be able to change your answers.",
      confirmAll: "Submit the exam? You will not be able to change your answers.",
      submitFail: "Could not submit: {e}", retry: " (trying again…)",
    },
    fr: {
      course: "Fondamentaux du génie logiciel",
      exam: "Examen final · {m} minutes",
      enterName: "Entrez votre prénom et votre nom",
      start: "Commencer l'examen",
      namePh: "Prénom Nom",
      note: "Le chronomètre démarre quand vous appuyez sur **Commencer** et continue même si vous fermez la page ; tapez le même nom pour revenir. Vos réponses sont enregistrées au fur et à mesure. Vous pouvez passer librement d'une question à l'autre avec les boutons numérotés, et changer de langue à tout moment. À la fin du temps, l'examen est rendu automatiquement.",
      timeLeft: "Temps restant",
      back: "Retour", next: "Suivant", grading: "Correction en cours…", submit: "Rendre l'examen", finish: "Terminer", details: "Détail",
      counter: "Question {n} sur {t}", part: "Partie {p} · {title}", qn: "Question {n}", partShort: "Partie {p}",
      kind_choice: "Choix multiple", kind_tdd: "TDD · faire passer le test", kind_unit: "Tests unitaires · écrire les tests",
      enlarge: "Agrandir", close: "Fermer",
      lg_person: "Personne", lg_system: "Système logiciel étudié", lg_container: "Conteneur", lg_external: "Système logiciel externe", lg_arrow: "Flèche pointillée : relation, [technologie]",
      testFirst: "Le test, écrit en premier. C'est la spécification :", yourCode: "Votre code, enregistré dans {file} :",
      run: "Lancer les tests", running: "Exécution des tests…", left: "{n} essai(s) restant(s) sur {t}", passedOn: "Réussi à l'essai {n}.",
      noLeft: "Plus aucun essai.", nextIn: " Question suivante dans 3 secondes…", attempt: "Essai {i} : {ok} test(s) réussi(s) sur {t}",
      fnGiven: "La fonction à tester, enregistrée dans {file} :", yourTests: "Vos tests, enregistrés dans {file} :", fullOn: "Tous les points à l'essai {n}.",
      attemptUnit: "Essai {i} : {points} point(s) sur {max}", ownTests: "Vos tests sur la fonction : {ok} sur {t} passent",
      fewTests: "Écrivez au moins 3 méthodes de test pour gagner le point de vos tests.",
      noBugs: "Vos tests doivent tous passer sur la fonction avant d'être lancés sur les bugs cachés.",
      bugs: "Bugs cachés détectés : {n} sur {t}", bugCaught: "détecté", bugMissed: "non détecté",
      confirmMissing: "{n} question(s) ne sont pas terminées. Rendre quand même ? Vous ne pourrez plus modifier vos réponses.",
      confirmAll: "Rendre l'examen ? Vous ne pourrez plus modifier vos réponses.",
      submitFail: "Impossible de rendre l'examen : {e}", retry: " (nouvel essai…)",
    },
  };

  const $ = (id) => document.getElementById(id);
  const lsGet = (k) => { try { return localStorage.getItem(k); } catch { return null; } };
  const lsSet = (k, v) => { try { localStorage.setItem(k, v); } catch {} };
  const lsDel = (k) => { try { localStorage.removeItem(k); } catch {} };
  let lang = (() => {
    const s = lsGet("sef-final:lang");
    if (s === "en" || s === "fr") return s;
    return (navigator.language || "").toLowerCase().startsWith("fr") ? "fr" : "en";
  })();
  const t = (key, vars = {}) => I18N[lang][key].replace(/\{(\w+)\}/g, (m, k) => (k in vars ? vars[k] : m));
  // Texts from the server come as {en, fr}; older or technical ones as plain strings.
  const tr = (x) => (x && typeof x === "object" && !Array.isArray(x) ? (x[lang] ?? x.en) : x);

  const ICON = {
    check: '<svg viewBox="0 0 24 24" class="ok" aria-hidden="true"><circle cx="12" cy="12" r="11" fill="currentColor"/><path d="m7 12.5 3.2 3.2L17 9" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    cross: '<svg viewBox="0 0 24 24" class="ko" aria-hidden="true"><circle cx="12" cy="12" r="11" fill="currentColor"/><path d="m8.5 8.5 7 7m0-7-7 7" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round"/></svg>',
    partial: '<svg viewBox="0 0 24 24" class="half" aria-hidden="true"><circle cx="12" cy="12" r="11" fill="currentColor"/><path d="M7.5 12h9" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round"/></svg>',
    tick: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12.5 4.5 4.5L19 7"/></svg>',
  };
  const show = (id) => { for (const s of ["start", "quiz", "done"]) $(s).classList.toggle("hidden", s !== id); };
  const el = (tag, cls, inner) => { const e = document.createElement(tag); if (cls) e.className = cls; if (inner !== undefined) e.innerHTML = inner; return e; };
  const escHtml = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  const esc = (s) => escHtml(s).replace(/"/g, "&quot;");
  const codeTag = (s) => `<code>${esc(s)}</code>`;

  // Light markup in the questions: `code` and **bold**.
  function render(text) {
    return esc(text).replace(/`([^`]+)`/g, "<code>$1</code>").replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
  }

  // Minimal Python highlighting: comments, strings, numbers, keywords, built-ins, defined names.
  const PY_KEYWORDS = "def|class|return|if|elif|else|for|while|in|not|and|or|is|None|True|False|yield|import|from|as|try|except|finally|raise|with|pass|break|continue|lambda|del|global|nonlocal|assert";
  const PY_BUILTINS = "print|len|range|iter|next|list|dict|set|tuple|str|int|float|bool|sum|min|max|sorted|reversed|enumerate|zip|isinstance|round|abs|type|super|object|IndexError|KeyError|ValueError|TypeError";
  const PY_TOKEN = new RegExp([
    String.raw`(#[^\n]*)`,                                                                   // 1 comment
    String.raw`("{3}[\s\S]*?"{3}|'{3}[\s\S]*?'{3}|"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*')`,  // 2 string
    String.raw`\b(def|class)(\s+)([A-Za-z_]\w*)`,                                            // 3-5 definition + name
    String.raw`(@[A-Za-z_][\w.]*|\bself\b)`,                                                 // 6 decorator, self
    String.raw`(\b\d+(?:\.\d+)?\b)`,                                                         // 7 number
    String.raw`\b(` + PY_KEYWORDS + String.raw`)\b`,                                         // 8 keyword
    String.raw`\b(` + PY_BUILTINS + String.raw`)\b`,                                         // 9 built-in
  ].join("|"), "g");
  function highlight(code) {
    return escHtml(code).replace(PY_TOKEN, (m, c, s, kw, sp, name, d, n, k, b) => {
      if (c) return `<span class="tok-c">${c}</span>`;
      if (s) return `<span class="tok-s">${s}</span>`;
      if (kw) return `<span class="tok-k">${kw}</span>${sp}<span class="tok-f">${name}</span>`;
      if (d) return `<span class="tok-d">${d}</span>`;
      if (n) return `<span class="tok-n">${n}</span>`;
      if (k) return `<span class="tok-k">${k}</span>`;
      if (b) return `<span class="tok-b">${b}</span>`;
      return m;
    });
  }

  // An editor = transparent textarea + synchronised coloured layer.
  function makeEditor(initial, placeholder) {
    const wrap = el("div", "editor-wrap");
    const layer = el("pre", "layer");
    layer.setAttribute("aria-hidden", "true");
    const ta = document.createElement("textarea");
    ta.spellcheck = false;
    ta.value = initial;
    if (placeholder) ta.placeholder = placeholder;
    const sync = () => { layer.innerHTML = highlight(ta.value) + "\n"; layer.scrollTop = ta.scrollTop; layer.scrollLeft = ta.scrollLeft; };
    ta.addEventListener("input", sync);
    ta.addEventListener("scroll", () => { layer.scrollTop = ta.scrollTop; layer.scrollLeft = ta.scrollLeft; });
    new ResizeObserver(() => { layer.style.height = ta.offsetHeight + "px"; }).observe(ta);
    ta.addEventListener("keydown", (e) => {
      if (e.key !== "Tab" || ta.readOnly) return;
      e.preventDefault();
      const s = ta.selectionStart, end = ta.selectionEnd;
      ta.value = ta.value.slice(0, s) + "    " + ta.value.slice(end);
      ta.selectionStart = ta.selectionEnd = s + 4;
      ta.dispatchEvent(new Event("input"));
    });
    wrap.append(layer, ta);
    sync();
    return { wrap, ta };
  }

  // ------------------------------------------------------------ C4 model of CampusLib
  const C4_FILL = { person: "#08427b", system: "#1168bd", container: "#438dd5", db: "#438dd5", external: "#8a8a8a" };
  const C4 = {
    context: {
      id: "context", title: "Level 1 · System Context diagram for CampusLib", w: 1240, h: 730,
      nodes: [
        { id: "student", kind: "person", x: 40, y: 20, w: 240, h: 170, name: "Student", type: "Person", desc: "A student of the university." },
        { id: "librarian", kind: "person", x: 960, y: 20, w: 240, h: 170, name: "Librarian", type: "Person", desc: "A member of the library staff." },
        { id: "mail", kind: "external", x: 40, y: 300, w: 240, h: 140, name: "Mail Server", type: "Software System, external", desc: "The university's existing email system." },
        { id: "lib", kind: "system", x: 480, y: 290, w: 280, h: 160, name: "CampusLib", type: "Software System", desc: "Lets students search, borrow and renew books, and librarians manage loans.", wrap: 30 },
        { id: "pay", kind: "external", x: 960, y: 300, w: 240, h: 140, name: "Payment Gateway", type: "Software System, external", desc: "Third-party online card payment provider." },
        { id: "sso", kind: "external", x: 480, y: 570, w: 280, h: 140, name: "University SSO", type: "Software System, external", desc: "Single sign-on for every university account.", wrap: 30 },
      ],
      edges: [
        { from: "student", to: "lib", label: "Searches, borrows and renews books using" },
        { from: "librarian", to: "lib", label: "Manages the catalogue and loans using" },
        { from: "lib", to: "mail", label: "Sends reminder emails using", wrap: 16 },
        { from: "mail", to: "student", label: "Delivers emails to" },
        { from: "lib", to: "pay", label: "Charges late fees using", wrap: 16 },
        { from: "lib", to: "sso", label: "Authenticates users with" },
      ],
    },
    container: {
      id: "container", title: "Level 2 · Container diagram for CampusLib", w: 1440, h: 860,
      boundary: { x: 20, y: 230, w: 1060, h: 600, name: "CampusLib", type: "[Software System]" },
      nodes: [
        { id: "student", kind: "person", x: 180, y: 10, w: 240, h: 170, name: "Student", type: "Person", desc: "A student of the university." },
        { id: "librarian", kind: "person", x: 760, y: 10, w: 240, h: 170, name: "Librarian", type: "Person", desc: "A member of the library staff." },
        { id: "spa", kind: "container", x: 420, y: 270, w: 240, h: 130, name: "Single-Page App", type: "Container: JavaScript, React", desc: "All the library features, in the browser." },
        { id: "api", kind: "container", x: 420, y: 470, w: 240, h: 130, name: "API Application", type: "Container: Python, FastAPI", desc: "Business rules: loans, renewals, late fees." },
        { id: "db", kind: "db", x: 40, y: 460, w: 240, h: 150, name: "Database", type: "Container: PostgreSQL", desc: "Stores books, users, loans and fees." },
        { id: "queue", kind: "container", x: 420, y: 670, w: 240, h: 130, name: "Message Queue", type: "Container: RabbitMQ", desc: "Holds the “loan due” events." },
        { id: "worker", kind: "container", x: 800, y: 670, w: 240, h: 130, name: "Notification Worker", type: "Container: Python", desc: "Turns events into reminder emails." },
        { id: "sso", kind: "external", x: 1180, y: 270, w: 240, h: 130, name: "University SSO", type: "Software System, external", desc: "Single sign-on for every university account." },
        { id: "pay", kind: "external", x: 1180, y: 470, w: 240, h: 130, name: "Payment Gateway", type: "Software System, external", desc: "Third-party online card payment provider." },
        { id: "mail", kind: "external", x: 1180, y: 670, w: 240, h: 130, name: "Mail Server", type: "Software System, external", desc: "The university's existing email system." },
      ],
      edges: [
        { from: "student", to: "spa", label: "Searches and borrows books using", tech: "HTTPS" },
        { from: "librarian", to: "spa", label: "Manages the catalogue and loans using", tech: "HTTPS" },
        { from: "spa", to: "api", label: "Makes API calls to", tech: "JSON/HTTPS", dx: 100, wrap: 24 },
        { from: "api", to: "db", label: "Reads from and writes to", tech: "SQL/TCP", wrap: 14 },
        { from: "api", to: "queue", label: "Publishes “loan due” events to", tech: "AMQP", dx: 112, wrap: 18 },
        { from: "worker", to: "queue", label: "Consumes events from", tech: "AMQP", wrap: 12 },
        { from: "worker", to: "mail", label: "Sends reminder emails using", tech: "SMTP", wrap: 14 },
        { from: "api", to: "sso", label: "Verifies logins with", tech: "OpenID Connect" },
        { from: "api", to: "pay", label: "Charges late fees using", tech: "HTTPS", wrap: 18 },
      ],
    },
  };
  // French text of the diagrams, keyed by the English text.
  const C4_FR = {
    "Level 1 · System Context diagram for CampusLib": "Niveau 1 · Diagramme de contexte système de CampusLib",
    "Level 2 · Container diagram for CampusLib": "Niveau 2 · Diagramme de conteneurs de CampusLib",
    "Student": "Étudiant", "Librarian": "Bibliothécaire", "Person": "Personne",
    "A student of the university.": "Un étudiant de l'université.",
    "A member of the library staff.": "Un membre du personnel de la bibliothèque.",
    "Mail Server": "Serveur de messagerie", "Payment Gateway": "Passerelle de paiement", "University SSO": "SSO de l'université",
    "Software System": "Système logiciel", "Software System, external": "Système logiciel externe", "[Software System]": "[Système logiciel]",
    "The university's existing email system.": "Le système de messagerie existant de l'université.",
    "Lets students search, borrow and renew books, and librarians manage loans.": "Permet aux étudiants de chercher, emprunter et renouveler des livres, et aux bibliothécaires de gérer les prêts.",
    "Third-party online card payment provider.": "Prestataire externe de paiement par carte en ligne.",
    "Single sign-on for every university account.": "Authentification unique pour tous les comptes de l'université.",
    "Single-Page App": "Application monopage", "API Application": "Application API", "Database": "Base de données",
    "Message Queue": "File de messages", "Notification Worker": "Service de notification",
    "Container: JavaScript, React": "Conteneur : JavaScript, React", "Container: Python, FastAPI": "Conteneur : Python, FastAPI",
    "Container: PostgreSQL": "Conteneur : PostgreSQL", "Container: RabbitMQ": "Conteneur : RabbitMQ", "Container: Python": "Conteneur : Python",
    "All the library features, in the browser.": "Toutes les fonctions de la bibliothèque, dans le navigateur.",
    "Business rules: loans, renewals, late fees.": "Règles métier : prêts, renouvellements, pénalités.",
    "Stores books, users, loans and fees.": "Stocke livres, utilisateurs, prêts et pénalités.",
    "Holds the “loan due” events.": "Contient les événements « prêt à échéance ».",
    "Turns events into reminder emails.": "Transforme les événements en e-mails de rappel.",
    "Searches, borrows and renews books using": "Cherche, emprunte et renouvelle des livres avec",
    "Manages the catalogue and loans using": "Gère le catalogue et les prêts avec",
    "Sends reminder emails using": "Envoie les e-mails de rappel avec",
    "Delivers emails to": "Remet les e-mails à",
    "Charges late fees using": "Encaisse les pénalités avec",
    "Authenticates users with": "Authentifie les utilisateurs avec",
    "Searches and borrows books using": "Cherche et emprunte des livres avec",
    "Makes API calls to": "Fait des appels d'API à",
    "Reads from and writes to": "Lit et écrit dans",
    "Publishes “loan due” events to": "Publie « prêt à échéance » dans",
    "Consumes events from": "Consomme les événements de",
    "Verifies logins with": "Vérifie les connexions avec",
  };
  const c4t = (s) => (lang === "fr" && C4_FR[s]) || s;

  const NS = "http://www.w3.org/2000/svg";
  function svg(tag, attrs, text) {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (text !== undefined) e.textContent = text;
    return e;
  }
  function wrapText(text, max) {
    const out = [];
    let line = "";
    for (const w of text.split(" ")) {
      if (line && (line + " " + w).length > max) { out.push(line); line = w; } else line = line ? line + " " + w : w;
    }
    if (line) out.push(line);
    return out;
  }
  // Font size that keeps `text` within `width` (approximation from the number of characters).
  const fit = (text, base, width, ratio) => Math.min(base, width / (text.length * ratio));
  // Point where the line from the centre of box n towards (tx, ty) leaves the box.
  function exitPoint(n, tx, ty) {
    const cx = n.x + n.w / 2, cy = n.y + n.h / 2, dx = tx - cx, dy = ty - cy;
    const s = Math.min(dx ? n.w / 2 / Math.abs(dx) : Infinity, dy ? n.h / 2 / Math.abs(dy) : Infinity);
    return [cx + dx * s, cy + dy * s];
  }
  function drawNode(n) {
    const g = svg("g");
    const fill = C4_FILL[n.kind];
    let top = n.y;
    if (n.kind === "person") {
      g.appendChild(svg("circle", { cx: n.x + n.w / 2, cy: n.y + 26, r: 26, fill }));
      top = n.y + 46;
      g.appendChild(svg("rect", { x: n.x, y: top, width: n.w, height: n.h - 46, rx: 28, fill }));
    } else if (n.kind === "db") {
      const { x, y, w, h } = n, ry = 14;
      g.appendChild(svg("path", { d: `M${x} ${y + ry} A${w / 2} ${ry} 0 0 1 ${x + w} ${y + ry} V${y + h - ry} A${w / 2} ${ry} 0 0 1 ${x} ${y + h - ry} Z`, fill }));
      g.appendChild(svg("path", { d: `M${x} ${y + ry} A${w / 2} ${ry} 0 0 0 ${x + w} ${y + ry}`, fill: "none", stroke: "#ffffff", "stroke-opacity": 0.6, "stroke-width": 1.5 }));
      top = y + 2 * ry;
    } else {
      g.appendChild(svg("rect", { x: n.x, y: n.y, width: n.w, height: n.h, rx: 10, fill }));
    }
    const name = c4t(n.name), type = `[${c4t(n.type)}]`;
    const lines = wrapText(c4t(n.desc), n.wrap || 26);
    const block = 22 + 26 + lines.length * 19;
    let y = top + (n.y + n.h - top - block) / 2 + 16;
    const cx = n.x + n.w / 2;
    g.appendChild(svg("text", { x: cx, y, "text-anchor": "middle", class: "n-name", style: `font-size:${fit(name, 20, n.w - 24, 0.6)}px` }, name)); y += 22;
    g.appendChild(svg("text", { x: cx, y, "text-anchor": "middle", class: "n-type", style: `font-size:${fit(type, 14, n.w - 20, 0.55)}px` }, type)); y += 26;
    for (const l of lines) { g.appendChild(svg("text", { x: cx, y, "text-anchor": "middle", class: "n-desc" }, l)); y += 19; }
    return g;
  }
  function drawLabel(l) {
    const g = svg("g");
    const rows = l.lines.map((s) => ({ s, c: "lbl" }));
    if (l.tech) rows.push({ s: `[${l.tech}]`, c: "lbl-tech" });
    const lh = 19, w = Math.max(...rows.map((r) => r.s.length)) * 8 + 16, h = rows.length * lh + 10;
    g.appendChild(svg("rect", { x: l.x - w / 2, y: l.y - h / 2, width: w, height: h, rx: 6, class: "lbl-bg" }));
    rows.forEach((r, i) => g.appendChild(svg("text", { x: l.x, y: l.y - h / 2 + lh * (i + 1), "text-anchor": "middle", class: r.c }, r.s)));
    return g;
  }
  function drawC4(spec) {
    const root = svg("svg", { viewBox: `0 0 ${spec.w} ${spec.h}`, class: "c4", role: "img", "aria-label": c4t(spec.title) });
    const marker = svg("marker", { id: "arrow-" + spec.id, viewBox: "0 0 10 10", refX: 10, refY: 5, markerWidth: 13, markerHeight: 13, markerUnits: "userSpaceOnUse", orient: "auto" });
    marker.appendChild(svg("path", { d: "M0 0 L10 5 L0 10 z", class: "arrow" }));
    const defs = svg("defs");
    defs.appendChild(marker);
    root.appendChild(defs);
    const b = spec.boundary;
    if (b) {
      root.appendChild(svg("rect", { x: b.x, y: b.y, width: b.w, height: b.h, rx: 12, class: "boundary" }));
      root.appendChild(svg("text", { x: b.x + 18, y: b.y + b.h - 36, class: "b-name" }, b.name));
      root.appendChild(svg("text", { x: b.x + 18, y: b.y + b.h - 15, class: "b-type" }, c4t(b.type)));
    }
    const byId = Object.fromEntries(spec.nodes.map((n) => [n.id, n]));
    const labels = [];
    for (const e of spec.edges) {
      const a = byId[e.from], z = byId[e.to];
      const [x1, y1] = exitPoint(a, z.x + z.w / 2, z.y + z.h / 2);
      const [x2, y2] = exitPoint(z, a.x + a.w / 2, a.y + a.h / 2);
      root.appendChild(svg("line", { x1, y1, x2, y2, class: "edge", "marker-end": `url(#arrow-${spec.id})` }));
      labels.push({ x: (x1 + x2) / 2 + (e.dx || 0), y: (y1 + y2) / 2 + (e.dy || 0), lines: wrapText(c4t(e.label), e.wrap || 20), tech: e.tech });
    }
    for (const n of spec.nodes) root.appendChild(drawNode(n));
    for (const l of labels) root.appendChild(drawLabel(l));
    return root;
  }
  function c4Figure(name) {
    const spec = C4[name];
    const fig = el("div", "figure");
    const bar = el("div", "fig-bar", `<span>${esc(c4t(spec.title))}</span>`);
    const zoom = el("button", "btn", t("enlarge"));
    zoom.addEventListener("click", () => { zoom.textContent = t(fig.classList.toggle("zoom") ? "close" : "enlarge"); });
    bar.appendChild(zoom);
    const legend = el("div", "legend", [["person", "lg_person"], ["system", "lg_system"], ["container", "lg_container"], ["external", "lg_external"]]
      .map(([k, key]) => `<span><i style="background:${C4_FILL[k]}"></i>${esc(t(key))}</span>`).join("") + `<span>${esc(t("lg_arrow"))}</span>`);
    fig.append(bar, drawC4(spec), legend);
    return fig;
  }
  document.addEventListener("keydown", (e) => {
    if (e.key !== "Escape") return;
    for (const f of document.querySelectorAll(".figure.zoom")) { f.classList.remove("zoom"); f.querySelector(".fig-bar .btn").textContent = t("enlarge"); }
  });

  // ------------------------------------------------------------ language
  function applyLang() {
    document.documentElement.lang = lang;
    for (const b of document.querySelectorAll("[data-set-lang]")) {
      b.classList.toggle("on", b.dataset.setLang === lang);
      b.setAttribute("aria-pressed", String(b.dataset.setLang === lang));
    }
    for (const e of document.querySelectorAll("[data-i18n]")) e.innerHTML = render(t(e.dataset.i18n, { m: MINUTES }));
    for (const e of document.querySelectorAll("[data-i18n-ph]")) e.placeholder = t(e.dataset.i18nPh);
    $("timer").title = t("timeLeft");
  }
  for (const b of document.querySelectorAll("[data-set-lang]")) {
    b.addEventListener("click", () => {
      lang = b.dataset.setLang;
      lsSet("sef-final:lang", lang);
      applyLang();
      if (!$("quiz").classList.contains("hidden") && questions.length) showQuestion();
      if (!$("done").classList.contains("hidden") && lastSummary) renderDone(lastSummary);
    });
  }

  // ------------------------------------------------------------ exam state
  // saved[id] keeps the answer of each question, in this browser and (every few seconds) on the server.
  let session = null, name = "", parts = {}, questions = [], index = 0, saved = {}, lastSummary = null;
  let deadline = 0, offset = 0, timer = null, submitting = false, lastAuto = 0, saveTimer = null, advanceTimer = null;
  const KEY = "sef-final:session";

  async function api(path, body) {
    const opts = body === undefined ? {} : { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) };
    const r = await fetch(path, opts);
    let data = {};
    try { data = await r.json(); } catch {}
    if (!r.ok) throw new Error(tr(data.error) || `error ${r.status}`);
    return data;
  }

  function store() {
    lsSet("sef-final:answers:" + session, JSON.stringify(saved));
    clearTimeout(saveTimer);
    saveTimer = setTimeout(() => { api("/api/save", { session, answers: saved }).catch(() => {}); }, 1500);
  }

  $("name").addEventListener("input", () => { $("begin").disabled = !$("name").value.trim(); });
  $("name").addEventListener("keydown", (e) => { if (e.key === "Enter" && $("name").value.trim()) $("begin").click(); });

  $("begin").addEventListener("click", async () => {
    $("begin").disabled = true;
    $("start-error").classList.add("hidden");
    try {
      enter(await api("/api/start", { name: $("name").value.trim(), lang }));
    } catch (e) {
      $("start-error").textContent = e.message;
      $("start-error").classList.remove("hidden");
      $("begin").disabled = false;
    }
  });

  function enter(data) {
    if (data.submitted) { lsDel(KEY); renderDone(data.summary); return; }
    session = data.session; name = data.name; parts = data.parts; questions = data.questions;
    deadline = data.deadline; offset = data.now - Date.now();
    lsSet(KEY, session);
    let local = null;
    try { local = JSON.parse(lsGet("sef-final:answers:" + session)); } catch {}
    saved = local || data.draft || {};
    index = 0; submitting = false;
    $("who").textContent = name;
    $("timer").classList.remove("hidden");
    show("quiz");
    buildNav();
    showQuestion();
    clearInterval(timer);
    tick();
    timer = setInterval(tick, 500);
  }

  function tick() {
    const left = Math.max(0, deadline - (Date.now() + offset));
    const s = Math.ceil(left / 1000);
    $("timer").textContent = `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
    $("timer").classList.toggle("warn", left <= 5 * 60 * 1000);
    if (left <= 0) submit(true);
  }

  function status(q) {
    const a = saved[q.id] || {};
    if (q.kind === "choice") return Number.isInteger(a.choice) ? "done" : "";
    return q.locked ? "done" : q.attempts.length ? "part" : "";
  }

  function buildNav() {
    const nav = $("nav");
    nav.innerHTML = "";
    let group = null;
    questions.forEach((q, i) => {
      if (!group || group.dataset.part !== q.part) {
        group = el("div", "group", `<span class="letter">${q.part}</span>`);
        group.dataset.part = q.part;
        nav.appendChild(group);
      }
      const b = el("button", "", String(i + 1));
      b.addEventListener("click", () => go(i));
      group.appendChild(b);
    });
    updateNav();
  }

  function updateNav() {
    $("nav").querySelectorAll("button").forEach((b, i) => {
      b.className = [status(questions[i]), i === index ? "current" : ""].join(" ").trim();
      b.title = t("qn", { n: i + 1 });
    });
  }

  function go(i) {
    if (i < 0 || i >= questions.length) return;
    index = i;
    showQuestion();
    window.scrollTo({ top: 0 });
  }

  function showQuestion() {
    clearTimeout(advanceTimer);
    const q = questions[index];
    $("head-title").textContent = t("kind_" + q.kind);
    $("counter").textContent = t("counter", { n: index + 1, t: questions.length });
    $("part").textContent = t("part", { p: q.part, title: tr(parts[q.part]) });
    $("question").innerHTML = render(tr(q.text));
    $("back").disabled = index === 0;
    $("next").disabled = index === questions.length - 1;
    $("submit").classList.toggle("dark", index === questions.length - 1);
    $("quiz-error").classList.add("hidden");
    const body = $("body");
    body.innerHTML = "";
    if (q.kind === "choice") renderChoice(q, body);
    else renderCode(q, body);
    updateNav();
  }

  function renderChoice(q, body) {
    if (q.figure) body.appendChild(c4Figure(q.figure));
    if (q.code) body.appendChild(el("pre", "", highlight(q.code)));
    const box = el("div", "options");
    tr(q.options).forEach((opt, i) => {
      const b = el("button", "option", `<span class="dot">${ICON.tick}</span><span class="tag">${"abcd"[i]}</span><span>${render(opt)}</span>`);
      if (saved[q.id] && saved[q.id].choice === i) b.classList.add("selected");
      b.addEventListener("click", () => {
        saved[q.id] = { choice: i };
        store();
        for (const c of box.children) c.classList.toggle("selected", c === b);
        updateNav();
      });
      box.appendChild(b);
    });
    body.appendChild(box);
  }

  function testRows(results) {
    return results.map((r) => `<li class="step"><span class="state">${r.ok ? ICON.check : ICON.cross}</span><span class="label"><code>${escHtml(r.name)}</code>${r.msg ? `<span class="msg">${escHtml(r.msg)}</span>` : ""}</span></li>`).join("");
  }

  function attemptHtml(q, at, i) {
    if (q.kind === "tdd") {
      const head = `<div class="attempt-head">${at.passed ? ICON.check : ICON.cross}<span>${esc(t("attempt", { i: i + 1, ok: at.ok, t: at.total }))}</span></div>`;
      if (at.error) return `<div class="attempt">${head}<span class="msg">${escHtml(tr(at.error))}</span></div>`;
      return `<div class="attempt">${head}<ul class="steps">${testRows(at.results)}</ul></div>`;
    }
    const icon = at.points >= q.max ? ICON.check : at.points > 0 ? ICON.partial : ICON.cross;
    let out = `<div class="attempt"><div class="attempt-head">${icon}<span>${esc(t("attemptUnit", { i: i + 1, points: at.points, max: q.max }))}</span></div>`;
    if (at.error) return out + `<span class="msg">${escHtml(tr(at.error))}</span></div>`;
    out += `<p class="sub-head">${esc(t("ownTests", { ok: at.ok, t: at.total }))}</p><ul class="steps">${testRows(at.results)}</ul>`;
    if (!at.passed) return out + `<p class="sub-head">${esc(t("noBugs"))}</p></div>`;
    if (at.few) out += `<p class="sub-head">${esc(t("fewTests"))}</p>`;
    out += `<p class="sub-head">${esc(t("bugs", { n: at.bugs.filter((b) => b.caught).length, t: at.bugs.length }))}</p><ul class="steps">`;
    out += at.bugs.map((b, k) => `<li class="step"><span class="state">${b.caught ? ICON.check : ICON.cross}</span><span class="label">Bug ${k + 1} · ${esc(t(b.caught ? "bugCaught" : "bugMissed"))}${b.label ? `<span class="hint">${esc(tr(b.label))}</span>` : ""}${b.hint ? `<span class="hint">${esc(tr(b.hint))}</span>` : ""}</span></li>`).join("");
    return out + "</ul></div>";
  }

  // A TDD exercise (the test is given) or a unit test exercise (the function is given).
  function renderCode(q, body) {
    const tdd = q.kind === "tdd";
    const given = tdd ? q.test : tr(q.source);
    body.appendChild(el("div", "code-head", `<span>${tdd ? esc(t("testFirst")) : t("fnGiven", { file: codeTag(q.module + ".py") })}</span>`));
    body.appendChild(el("pre", "", highlight(given)));
    body.appendChild(el("div", "code-head", `<span>${t(tdd ? "yourCode" : "yourTests", { file: codeTag(tdd ? "solution.py" : `test_${q.module}.py`) })}</span>`));
    const ed = makeEditor(saved[q.id] && typeof saved[q.id].text === "string" ? saved[q.id].text : q.starter);
    ed.ta.addEventListener("input", () => { saved[q.id] = { text: ed.ta.value }; store(); });
    body.appendChild(ed.wrap);
    const row = el("div", "actions");
    const run = el("button", "btn dark", esc(t("run")));
    const info = el("span", "busy");
    row.append(run, info);
    const log = el("div", "attempts");
    body.append(row, log);

    const paint = () => {
      log.innerHTML = q.attempts.map((at, i) => attemptHtml(q, at, i)).reverse().join("");
      ed.ta.readOnly = q.locked;
      run.disabled = q.locked;
      if (q.passed) info.textContent = t(tdd ? "passedOn" : "fullOn", { n: q.attempts.length });
      else if (q.locked) info.textContent = t("noLeft");
      else info.textContent = t("left", { n: q.max_tries - q.attempts.length, t: q.max_tries });
    };
    paint();

    run.addEventListener("click", async () => {
      if (!ed.ta.value.trim()) return;
      run.disabled = true;
      info.textContent = t("running");
      saved[q.id] = { text: ed.ta.value };
      store();
      try {
        const r = await api("/api/attempt", { session, id: q.id, code: ed.ta.value });
        Object.assign(q, { attempts: r.attempts, locked: r.locked, passed: r.passed });
      } catch (e) {
        $("quiz-error").textContent = e.message;
        $("quiz-error").classList.remove("hidden");
      }
      paint();
      updateNav();
      if (q.locked && index < questions.length - 1) {
        info.textContent += t("nextIn");
        advanceTimer = setTimeout(() => { if (questions[index] === q) go(index + 1); }, 3000);
      }
    });
  }

  $("back").addEventListener("click", () => go(index - 1));
  $("next").addEventListener("click", () => go(index + 1));
  $("submit").addEventListener("click", () => submit(false));

  async function submit(auto) {
    if (submitting || !session) return;
    if (auto) {
      if (Date.now() - lastAuto < 5000) return;
      lastAuto = Date.now();
    } else {
      const missing = questions.filter((q) => status(q) !== "done").length;
      if (!confirm(missing ? t("confirmMissing", { n: missing }) : t("confirmAll"))) return;
    }
    submitting = true;
    clearTimeout(saveTimer);
    $("submit").disabled = true;
    $("busy").classList.remove("hidden");
    $("quiz-error").classList.add("hidden");
    try {
      const r = await api("/api/submit", { session, answers: saved, lang });
      lsDel(KEY);
      lsDel("sef-final:answers:" + session);
      renderDone(r);
    } catch (e) {
      $("quiz-error").textContent = t("submitFail", { e: e.message }) + (auto ? t("retry") : "");
      $("quiz-error").classList.remove("hidden");
      submitting = false;
    } finally {
      $("busy").classList.add("hidden");
      $("submit").disabled = false;
    }
  }

  function renderDone(r) {
    lastSummary = r;
    clearInterval(timer);
    clearTimeout(advanceTimer);
    $("timer").classList.add("hidden");
    $("done-state").innerHTML = ICON.check;
    $("done-title").textContent = r.name;
    $("score").textContent = `${r.score} / ${r.total}`;
    $("details").innerHTML = r.details.map((d) => {
      const icon = d.points >= d.max ? ICON.check : d.points > 0 ? ICON.partial : ICON.cross;
      return `<li><div class="step"><span class="state">${icon}</span><span class="label">${esc(t("qn", { n: d.n }))}<span class="sub">${esc(t("partShort", { p: d.part }))} · ${esc(t("kind_" + d.kind))}</span></span><span class="sub">${d.points}/${d.max}</span></div></li>`;
    }).join("");
    show("done");
  }

  $("finish").addEventListener("click", () => {
    session = null; name = ""; questions = []; saved = {}; submitting = false; lastSummary = null;
    $("name").value = "";
    $("begin").disabled = true;
    show("start");
    $("name").focus();
  });

  applyLang();
  // Coming back to an exam already started in this browser.
  (async () => {
    const id = lsGet(KEY);
    if (id) {
      try { enter(await api("/api/session?id=" + encodeURIComponent(id))); return; } catch { lsDel(KEY); }
    }
    $("name").focus();
  })();
</script>
</body>
</html>
"""


def src(text):
    return textwrap.dedent(text).strip("\n") + "\n"


def bi(en, fr=None):
    """A text in both languages; without a French version the English one is used."""
    return {"en": en, "fr": en if fr is None else fr}


# ---------------------------------------------------------------- organisation of the exam
# Part letter -> (title, suggested minutes).
PARTS = {
    "A": (bi("Software lifecycle, requirements, user stories and scoping",
             "Cycle de vie du logiciel, exigences, user stories et périmètre"), 8),
    "B": (bi("Programming basics (variables, data types, if, for, while) and UML",
             "Bases de la programmation (variables, types, if, for, while) et UML"), 20),
    "C": (bi("Version control: Git workflows and branching",
             "Gestion de versions : workflows Git et branches"), 5),
    "D": (bi("Testing: unit tests and TDD",
             "Tests : tests unitaires et TDD"), 15),
    "E": (bi("Programming: read and write Python code",
             "Programmation : lire et écrire du code Python"), 20),
}
# (group, part, how many questions drawn from the group), in the order the student sees them.
MIX = [
    ("lifecycle", "A", 6),
    ("basics", "B", 4),
    ("basics_tdd", "B", 2),
    ("uml", "B", 2),
    ("git", "C", 3),
    ("workflow", "C", 1),
    ("testing", "D", 3),
    ("unit", "D", 1),
    ("code", "E", 4),
    ("tdd", "E", 1),
]
# Groups whose questions keep the order of the bank instead of a random order.
KEEP_ORDER = {"basics_tdd"}

# ---------------------------------------------------------------- multiple choice (English)
# A question may carry "code": a short Python program shown under the question.
CHOICE = [
    # Part A: lifecycle, requirements, user stories, scoping
    {"id": "FL1", "group": "lifecycle", "correct": 0,
     "text": "What is the **first** phase of the classic **Waterfall** model?",
     "options": ["Requirements",
                 "Testing",
                 "Deployment",
                 "Maintenance"]},
    {"id": "FL2", "group": "lifecycle", "correct": 0,
     "text": "In Scrum (an Agile method), the work is done in short cycles of one to four weeks. What is one cycle called?",
     "options": ["A sprint",
                 "A waterfall",
                 "A merge request",
                 "A container"]},
    {"id": "FL3", "group": "lifecycle", "correct": 0,
     "text": "A **functional** requirement describes something the system **does**. Which one is functional?",
     "options": ["A student can search for a book by its title.",
                 "Every page loads in less than 2 seconds.",
                 "The system is available 99 % of the time.",
                 "The code is written in Python."]},
    {"id": "FL4", "group": "lifecycle", "correct": 2,
     "text": "A **non-functional** requirement describes a **quality** of the system (speed, security, availability…). Which one is non-functional?",
     "options": ["A librarian can add a new book.",
                 "A student can renew a loan.",
                 "Every page loads in less than 2 seconds.",
                 "A student can pay a late fee online."]},
    {"id": "FL5", "group": "lifecycle", "correct": 0,
     "text": "Complete the user story: “As a student, I want to see the list of my loans **…**”",
     "options": ["so that I know when to return my books.",
                 "using a React component.",
                 "and the system shall have a table.",
                 "in the PostgreSQL database."]},
    {"id": "FL6", "group": "lifecycle", "correct": 0,
     "text": "In the user story “As a **librarian**, I want to add a new book so that students can borrow it”, who is the user of the feature?",
     "options": ["The librarian",
                 "The student",
                 "The developer",
                 "The database"]},
    {"id": "FL8", "group": "lifecycle", "correct": 0,
     "text": "In **MoSCoW** prioritisation, what does **Must have** mean?",
     "options": ["Without it, the product cannot be delivered.",
                 "Nice to have, only if there is time left.",
                 "It will not be done this time.",
                 "It must be removed from the project."]},
    {"id": "FL9", "group": "lifecycle", "correct": 0,
     "text": "What is an **MVP** (Minimum Viable Product)?",
     "options": ["The smallest version of the product that is already useful to real users.",
                 "The final product, with every feature.",
                 "The most expensive version of the product.",
                 "A list of the bugs of the product."]},
    {"id": "FL10", "group": "lifecycle", "correct": 0,
     "text": "The client keeps asking for new features, but the deadline and the budget stay the same. What is this problem called?",
     "options": ["Scope creep",
                 "Refactoring",
                 "A merge conflict",
                 "Unit testing"]},

    # Part B: programming basics (variables, data types, if, for, while)
    {"id": "FB1", "group": "basics", "correct": 0,
     "text": "What is the **type** of the value `3.14`?",
     "options": ["`float`", "`int`", "`str`", "`bool`"]},
    {"id": "FB2", "group": "basics", "correct": 0,
     "text": "What is the **type** of the value `\"42\"` (with the quotes)?",
     "options": ["`str`", "`int`", "`float`", "`bool`"]},
    {"id": "FB3", "group": "basics", "correct": 0,
     "text": "Which value is a **bool** (a boolean)?",
     "options": ["`True`", "`\"True\"`", "`1.5`", "`[True]`"]},
    {"id": "FB4", "group": "basics", "correct": 0,
     "text": "What does this program print?",
     "code": "a = 10\nb = 3\na = b\nprint(a)\n",
     "options": ["`3`", "`10`", "`13`", "`b`"]},
    {"id": "FB5", "group": "basics", "correct": 0,
     "text": "What does this program print?",
     "code": "x = 7\nif x > 10:\n    print(\"big\")\nelif x > 5:\n    print(\"medium\")\nelse:\n    print(\"small\")\n",
     "options": ["`medium`", "`big`", "`small`", "`medium` then `small`"]},
    {"id": "FB6", "group": "basics", "correct": 0,
     "text": "What does this program print?",
     "code": "for i in range(3):\n    print(i)\n",
     "options": ["`0`, `1`, `2`, one number per line",
                 "`1`, `2`, `3`, one number per line",
                 "`0`, `1`, `2`, `3`, one number per line",
                 "`3` only"]},
    {"id": "FB7", "group": "basics", "correct": 0,
     "text": "What does this program print?",
     "code": "n = 1\nwhile n < 20:\n    n = n * 2\nprint(n)\n",
     "options": ["`32`", "`16`", "`20`", "`2`"]},
    {"id": "FB8", "group": "basics", "correct": 0,
     "text": "You must repeat an action **until a condition becomes false**, and you do not know in advance how many times. Which instruction fits best?",
     "options": ["`while`", "`if`", "`def`", "`import`"]},
    {"id": "FB9", "group": "basics", "correct": 0,
     "text": "What does this program print?",
     "code": "print(str(5) + \"5\")\n",
     "options": ["`55`", "`10`", "`5 5`", "An error"]},
    {"id": "FB10", "group": "basics", "correct": 0,
     "text": "What does this program print?",
     "code": "print(int(\"4\") + 1)\n",
     "options": ["`5`", "`41`", "`\"4\" + 1`", "An error"]},

    # Part B: UML
    {"id": "FU1", "group": "uml", "correct": 0,
     "text": "A UML class box has three parts: the class name at the top, then two more parts. What is in the **middle** part?",
     "options": ["The attributes",
                 "The methods",
                 "The tests",
                 "The database tables"]},
    {"id": "FU2", "group": "uml", "correct": 0,
     "text": "In a UML class box, what does the **+** mean in `+ borrow(book): bool`?",
     "options": ["The method is public",
                 "The method is private",
                 "The method was added recently",
                 "The method adds two numbers"]},
    {"id": "FU3", "group": "uml", "correct": 0,
     "text": "In a UML class diagram, `Student` **inherits** from `Person`. Which sentence is true?",
     "options": ["A Student is a kind of Person.",
                 "A Person is a kind of Student.",
                 "A Student contains many Persons.",
                 "Student and Person are not related."]},
    {"id": "FU4", "group": "uml", "correct": 0,
     "text": "In UML, what does the multiplicity `0..*` mean?",
     "options": ["Zero or more",
                 "Exactly zero",
                 "Exactly one",
                 "At least two"]},
    {"id": "FU5", "group": "uml", "correct": 0,
     "text": "Which UML diagram shows the **classes** of a program, with their attributes and methods?",
     "options": ["Class diagram",
                 "Sequence diagram",
                 "Use case diagram",
                 "C4 System Context diagram"]},

    # Part C: version control
    {"id": "FG1", "group": "git", "correct": 0,
     "text": "Which command copies a remote repository (for example from GitLab) to your computer **for the first time**?",
     "options": ["`git clone <url>`",
                 "`git push`",
                 "`git commit`",
                 "`git merge`"]},
    {"id": "FG2", "group": "git", "correct": 0,
     "text": "Which command shows which files you have modified or staged?",
     "options": ["`git status`",
                 "`git push`",
                 "`git clone`",
                 "`git switch -c`"]},
    {"id": "FG3", "group": "git", "correct": 0,
     "text": "Which command brings the new commits of your teammates from the remote repository into your current branch?",
     "options": ["`git pull`",
                 "`git push`",
                 "`git add .`",
                 "`git init`"]},
    {"id": "FG4", "group": "git", "correct": 0,
     "text": "What is a **branch** in Git?",
     "options": ["A separate line of work: you can change the code without touching main.",
                 "A copy of the repository on a USB stick.",
                 "A file that lists the bugs.",
                 "A test that fails."]},
    {"id": "FG5", "group": "git", "correct": 0,
     "text": "Git reports a **merge conflict** in a file. What do you do?",
     "options": ["Open the file, keep the correct code, then `git add` the file and commit.",
                 "Delete the repository and start again.",
                 "Nothing: Git fixes it alone.",
                 "Turn off the computer."]},
    {"id": "FG6", "group": "git", "correct": 0,
     "text": "Which command creates a commit with the message “Add late fee function”?",
     "options": ["`git commit -m \"Add late fee function\"`",
                 "`git push -m \"Add late fee function\"`",
                 "`git add \"Add late fee function\"`",
                 "`git branch \"Add late fee function\"`"]},

    # Part C: the everyday feature branch workflow
    {"id": "FW1", "group": "workflow", "correct": 0,
     "text": "You start working on a new feature with the **feature branch workflow**. What do you do **first**?",
     "options": ["Create a new branch from main",
                 "Merge your work into main",
                 "Open a merge request",
                 "Delete the main branch"]},
    {"id": "FW2", "group": "workflow", "correct": 0,
     "text": "You created a new file and want to send it to GitLab. In which order do you run the commands?",
     "options": ["`git add` → `git commit` → `git push`",
                 "`git push` → `git commit` → `git add`",
                 "`git commit` → `git add` → `git push`",
                 "`git push` → `git add` → `git commit`"]},
    {"id": "FW3", "group": "workflow", "correct": 0,
     "text": "Who should read your code **before** it is merged into main?",
     "options": ["A teammate, who reviews the merge request",
                 "Nobody",
                 "Only the client",
                 "The database"]},
    {"id": "FW4", "group": "workflow", "correct": 0,
     "text": "You pushed your branch `feature/late-fee`. How do you ask for it to be merged into main?",
     "options": ["Open a merge request on GitLab",
                 "Run `git clone`",
                 "Send the files by email",
                 "Create a new repository"]},

    # Part D: testing
    {"id": "FT1", "group": "testing", "correct": 0,
     "text": "In **TDD**, what do you write **first**?",
     "options": ["A test that fails",
                 "All the code",
                 "The documentation",
                 "The user interface"]},
    {"id": "FT2", "group": "testing", "correct": 0,
     "text": "In the TDD cycle, the step is **Red**. What does that mean?",
     "options": ["The test fails",
                 "The test passes",
                 "The test was deleted",
                 "The code is being cleaned up"]},
    {"id": "FT3", "group": "testing", "correct": 0,
     "text": "Which line checks that `add(2, 3)` returns `5`?",
     "options": ["`self.assertEqual(add(2, 3), 5)`",
                 "`self.assertTrue(5)`",
                 "`self.assertFalse(add(2, 3))`",
                 "`print(add(2, 3))`"]},
    {"id": "FT4", "group": "testing", "correct": 0,
     "text": "A function accepts ages from 18 to 65 (both included). Which value is a **boundary** test?",
     "options": ["18",
                 "30",
                 "40",
                 "50"]},
    {"id": "FT5", "group": "testing", "correct": 0,
     "text": "Which line checks that `is_empty([])` returns `True`?",
     "options": ["`self.assertTrue(is_empty([]))`",
                 "`self.assertFalse(is_empty([]))`",
                 "`self.assertEqual(is_empty([]), [])`",
                 "`self.assertRaises(ValueError)`"]},
    {"id": "FT6", "group": "testing", "correct": 0,
     "text": "Why do we write unit tests?",
     "options": ["To check automatically that the code does what it should, and to see quickly when a change breaks it.",
                 "To make the program run faster.",
                 "To replace the user stories.",
                 "Because Git cannot commit without them."]},

    # Part E: reading code (the program is shown under the question)
    {"id": "FK1", "group": "code", "correct": 0,
     "text": "What does this program print?",
     "code": "x = 5\nx = x + 3\nprint(x)\n",
     "options": ["`8`", "`5`", "`53`", "`x + 3`"]},
    {"id": "FK2", "group": "code", "correct": 0,
     "text": "What does this program print?",
     "code": "def double(n):\n    return n * 2\n\n\nprint(double(4))\n",
     "options": ["`8`", "`4`", "`44`", "`double`"]},
    {"id": "FK3", "group": "code", "correct": 0,
     "text": "What does this program print?",
     "code": "total = 0\nfor n in [1, 2, 3]:\n    total = total + n\nprint(total)\n",
     "options": ["`6`", "`3`", "`123`", "`0`"]},
    {"id": "FK4", "group": "code", "correct": 0,
     "text": "What does this program print?",
     "code": "age = 16\nif age >= 18:\n    print(\"adult\")\nelse:\n    print(\"minor\")\n",
     "options": ["`minor`", "`adult`", "`adult` then `minor`", "Nothing"]},
    {"id": "FK5", "group": "code", "correct": 0,
     "text": "What does this program print?",
     "code": "books = [\"Dune\", \"Emma\", \"Ulysses\"]\nprint(len(books))\n",
     "options": ["`3`", "`2`", "`4`", "`Dune`"]},
    {"id": "FK6", "group": "code", "correct": 0,
     "text": "What does this program print? (Remember: in Python, the first element of a list has index 0.)",
     "code": "books = [\"Dune\", \"Emma\", \"Ulysses\"]\nprint(books[0])\n",
     "options": ["`Dune`", "`Emma`", "`Ulysses`", "An error"]},
    {"id": "FK7", "group": "code", "correct": 0,
     "text": "What does this program print?",
     "code": "count = 0\nfor n in [4, 7, 10, 3]:\n    if n > 5:\n        count = count + 1\nprint(count)\n",
     "options": ["`2`", "`4`", "`1`", "`17`"]},
    {"id": "FK8", "group": "code", "correct": 0,
     "text": "What does this program print?",
     "code": "def is_even(n):\n    return n % 2 == 0\n\n\nprint(is_even(7))\n",
     "options": ["`False`", "`True`", "`7`", "`1`"]},
    {"id": "FK9", "group": "code", "correct": 0,
     "text": "What does this program print?",
     "code": "n = 3\nwhile n > 0:\n    print(n)\n    n = n - 1\n",
     "options": ["`3`, `2`, `1`, one number per line",
                 "`1`, `2`, `3`, one number per line",
                 "`3` only",
                 "It never stops"]},
    {"id": "FK10", "group": "code", "correct": 0,
     "text": "What does this program print?",
     "code": "name = \"Ada\"\nprint(\"Hello, \" + name + \"!\")\n",
     "options": ["`Hello, Ada!`", "`Hello, name!`", "`Hello, + name + !`", "An error"]},
]

# ---------------------------------------------------------------- multiple choice (French)
# id -> (text, options in the same order as the English ones; None when they are identical).
CHOICE_FR = {
    "FL1": ("Quelle est la **première** phase du modèle classique en **cascade** (Waterfall) ?",
            ["Les exigences",
             "Les tests",
             "Le déploiement",
             "La maintenance"]),
    "FL2": ("En Scrum (une méthode Agile), le travail se fait en cycles courts d'une à quatre semaines. Comment s'appelle un cycle ?",
            ["Un sprint",
             "Une cascade",
             "Une merge request",
             "Un conteneur"]),
    "FL3": ("Une exigence **fonctionnelle** décrit quelque chose que le système **fait**. Laquelle est fonctionnelle ?",
            ["Un étudiant peut chercher un livre par son titre.",
             "Chaque page se charge en moins de 2 secondes.",
             "Le système est disponible 99 % du temps.",
             "Le code est écrit en Python."]),
    "FL4": ("Une exigence **non fonctionnelle** décrit une **qualité** du système (vitesse, sécurité, disponibilité…). Laquelle est non fonctionnelle ?",
            ["Un bibliothécaire peut ajouter un nouveau livre.",
             "Un étudiant peut renouveler un prêt.",
             "Chaque page se charge en moins de 2 secondes.",
             "Un étudiant peut payer une pénalité de retard en ligne."]),
    "FL5": ("Complétez la user story : « En tant qu'étudiant, je veux voir la liste de mes prêts **…** »",
            ["afin de savoir quand rendre mes livres.",
             "avec un composant React.",
             "et le système doit avoir un tableau.",
             "dans la base de données PostgreSQL."]),
    "FL6": ("Dans la user story « En tant que **bibliothécaire**, je veux ajouter un nouveau livre afin que les étudiants puissent l'emprunter », qui est l'utilisateur de la fonctionnalité ?",
            ["Le bibliothécaire",
             "L'étudiant",
             "Le développeur",
             "La base de données"]),
    "FL8": ("Dans la priorisation **MoSCoW**, que signifie **Must have** ?",
            ["Sans cet élément, le produit ne peut pas être livré.",
             "Bien d'avoir, seulement s'il reste du temps.",
             "Cet élément ne sera pas fait cette fois-ci.",
             "Cet élément doit être retiré du projet."]),
    "FL9": ("Qu'est-ce qu'un **MVP** (produit minimum viable) ?",
            ["La plus petite version du produit qui est déjà utile à de vrais utilisateurs.",
             "Le produit final, avec toutes les fonctionnalités.",
             "La version la plus chère du produit.",
             "La liste des bugs du produit."]),
    "FL10": ("Le client demande sans cesse de nouvelles fonctionnalités, mais la date de livraison et le budget restent les mêmes. Comment s'appelle ce problème ?",
             ["La dérive du périmètre (scope creep)",
              "La refactorisation",
              "Un conflit de fusion",
              "Les tests unitaires"]),

    "FB1": ("Quel est le **type** de la valeur `3.14` ?", None),
    "FB2": ("Quel est le **type** de la valeur `\"42\"` (avec les guillemets) ?", None),
    "FB3": ("Quelle valeur est un **bool** (un booléen) ?", None),
    "FB4": ("Qu'affiche ce programme ?", None),
    "FB5": ("Qu'affiche ce programme ?",
            ["`medium`", "`big`", "`small`", "`medium` puis `small`"]),
    "FB6": ("Qu'affiche ce programme ?",
            ["`0`, `1`, `2`, un nombre par ligne",
             "`1`, `2`, `3`, un nombre par ligne",
             "`0`, `1`, `2`, `3`, un nombre par ligne",
             "`3` seulement"]),
    "FB7": ("Qu'affiche ce programme ?", None),
    "FB8": ("Vous devez répéter une action **jusqu'à ce qu'une condition devienne fausse**, sans savoir à l'avance combien de fois. Quelle instruction convient le mieux ?", None),
    "FB9": ("Qu'affiche ce programme ?",
            ["`55`", "`10`", "`5 5`", "Une erreur"]),
    "FB10": ("Qu'affiche ce programme ?",
             ["`5`", "`41`", "`\"4\" + 1`", "Une erreur"]),

    "FU1": ("Une boîte de classe UML a trois parties : le nom de la classe en haut, puis deux autres parties. Que contient la partie **du milieu** ?",
            ["Les attributs",
             "Les méthodes",
             "Les tests",
             "Les tables de la base de données"]),
    "FU2": ("Dans une boîte de classe UML, que signifie le **+** dans `+ borrow(book): bool` ?",
            ["La méthode est publique",
             "La méthode est privée",
             "La méthode a été ajoutée récemment",
             "La méthode additionne deux nombres"]),
    "FU3": ("Dans un diagramme de classes UML, `Student` **hérite** de `Person`. Quelle phrase est vraie ?",
            ["Un Student est une sorte de Person.",
             "Une Person est une sorte de Student.",
             "Un Student contient plusieurs Persons.",
             "Student et Person n'ont aucun lien."]),
    "FU4": ("En UML, que signifie la multiplicité `0..*` ?",
            ["Zéro ou plusieurs",
             "Exactement zéro",
             "Exactement un",
             "Au moins deux"]),
    "FU5": ("Quel diagramme UML montre les **classes** d'un programme, avec leurs attributs et leurs méthodes ?",
            ["Diagramme de classes",
             "Diagramme de séquence",
             "Diagramme de cas d'utilisation",
             "Diagramme de contexte système C4"]),

    "FG1": ("Quelle commande copie un dépôt distant (par exemple sur GitLab) sur votre ordinateur **pour la première fois** ?", None),
    "FG2": ("Quelle commande montre les fichiers que vous avez modifiés ou indexés ?", None),
    "FG3": ("Quelle commande récupère les nouveaux commits de vos coéquipiers depuis le dépôt distant, dans votre branche courante ?", None),
    "FG4": ("Qu'est-ce qu'une **branche** dans Git ?",
            ["Une ligne de travail séparée : on peut modifier le code sans toucher à main.",
             "Une copie du dépôt sur une clé USB.",
             "Un fichier qui liste les bugs.",
             "Un test qui échoue."]),
    "FG5": ("Git signale un **conflit de fusion** dans un fichier. Que faites-vous ?",
            ["J'ouvre le fichier, je garde le bon code, puis je fais `git add` du fichier et un commit.",
             "Je supprime le dépôt et je recommence.",
             "Rien : Git le corrige tout seul.",
             "J'éteins l'ordinateur."]),
    "FG6": ("Quelle commande crée un commit avec le message « Add late fee function » ?", None),

    "FW1": ("Vous commencez une nouvelle fonctionnalité avec le **workflow par branches de fonctionnalité**. Que faites-vous **en premier** ?",
            ["Créer une nouvelle branche à partir de main",
             "Fusionner votre travail dans main",
             "Ouvrir une merge request",
             "Supprimer la branche main"]),
    "FW2": ("Vous avez créé un nouveau fichier et voulez l'envoyer sur GitLab. Dans quel ordre lancez-vous les commandes ?", None),
    "FW3": ("Qui doit lire votre code **avant** qu'il soit fusionné dans main ?",
            ["Un coéquipier, qui relit la merge request",
             "Personne",
             "Seulement le client",
             "La base de données"]),
    "FW4": ("Vous avez poussé votre branche `feature/late-fee`. Comment demandez-vous qu'elle soit fusionnée dans main ?",
            ["J'ouvre une merge request sur GitLab",
             "Je lance `git clone`",
             "J'envoie les fichiers par e-mail",
             "Je crée un nouveau dépôt"]),

    "FT1": ("En **TDD**, qu'écrit-on **en premier** ?",
            ["Un test qui échoue",
             "Tout le code",
             "La documentation",
             "L'interface utilisateur"]),
    "FT2": ("Dans le cycle TDD, l'étape est **Rouge**. Qu'est-ce que cela signifie ?",
            ["Le test échoue",
             "Le test passe",
             "Le test a été supprimé",
             "On est en train de nettoyer le code"]),
    "FT3": ("Quelle ligne vérifie que `add(2, 3)` renvoie `5` ?", None),
    "FT4": ("Une fonction accepte les âges de 18 à 65 ans (bornes incluses). Quelle valeur est un test **aux limites** ?", None),
    "FT5": ("Quelle ligne vérifie que `is_empty([])` renvoie `True` ?", None),
    "FT6": ("Pourquoi écrit-on des tests unitaires ?",
            ["Pour vérifier automatiquement que le code fait ce qu'il doit faire, et voir vite quand une modification le casse.",
             "Pour que le programme s'exécute plus vite.",
             "Pour remplacer les user stories.",
             "Parce que Git ne peut pas faire de commit sans eux."]),

    "FK1": ("Qu'affiche ce programme ?", None),
    "FK2": ("Qu'affiche ce programme ?", None),
    "FK3": ("Qu'affiche ce programme ?", None),
    "FK4": ("Qu'affiche ce programme ?",
            ["`minor`", "`adult`", "`adult` puis `minor`", "Rien"]),
    "FK5": ("Qu'affiche ce programme ?", None),
    "FK6": ("Qu'affiche ce programme ? (Rappel : en Python, le premier élément d'une liste a l'indice 0.)",
            ["`Dune`", "`Emma`", "`Ulysses`", "Une erreur"]),
    "FK7": ("Qu'affiche ce programme ?", None),
    "FK8": ("Qu'affiche ce programme ?", None),
    "FK9": ("Qu'affiche ce programme ?",
            ["`3`, `2`, `1`, un nombre par ligne",
             "`1`, `2`, `3`, un nombre par ligne",
             "`3` seulement",
             "Il ne s'arrête jamais"]),
    "FK10": ("Qu'affiche ce programme ?",
             ["`Hello, Ada!`", "`Hello, name!`", "`Hello, + name + !`", "Une erreur"]),
}

# ---------------------------------------------------------------- TDD: the test is given, the student writes the function
TDD_TEXT = bi(
    "In TDD the test is written **first**. Here is the test for `{func}`: it is the specification. "
    "Read the comment at the top of the test, then write the function so that every test passes. "
    "You have **{tries} attempts**: each click on **Run the tests** "
    "uses one. After a pass, or after {tries} failed attempts, the exam moves on to the next question.",
    "En TDD, le test est écrit **en premier**. Voici le test de `{func}` : c'est la spécification. "
    "Lisez le commentaire en haut du test, puis écrivez la fonction pour que tous les tests passent. "
    "Vous avez **{tries} essais** : chaque clic sur **Lancer les tests** "
    "en utilise un. Après une réussite, ou après {tries} essais ratés, l'examen passe à la question suivante.")

# Part B: is_adult (if) and sum_to (a loop). Part E: letter_grade (if / elif).
TDD = [
    {"id": "TB1", "group": "basics_tdd", "func": "is_adult", "args": "age", "test": src('''
        import unittest
        from solution import is_adult

        # A person is an adult from 18 years old.
        # is_adult returns True for an adult, False otherwise.


        class TestIsAdult(unittest.TestCase):
            def test_18_is_adult(self):
                self.assertTrue(is_adult(18))

            def test_30_is_adult(self):
                self.assertTrue(is_adult(30))

            def test_17_is_not_adult(self):
                self.assertFalse(is_adult(17))

            def test_0_is_not_adult(self):
                self.assertFalse(is_adult(0))
     ''')},
    {"id": "TB2", "group": "basics_tdd", "func": "sum_to", "args": "n", "test": src('''
        import unittest
        from solution import sum_to

        # sum_to(n) adds the whole numbers from 1 to n.
        # Example: sum_to(4) = 1 + 2 + 3 + 4 = 10.
        # If n is 0 or negative, the result is 0.
        # Use a for loop or a while loop.


        class TestSumTo(unittest.TestCase):
            def test_sum_to_4_is_10(self):
                self.assertEqual(sum_to(4), 10)

            def test_sum_to_1_is_1(self):
                self.assertEqual(sum_to(1), 1)

            def test_sum_to_10_is_55(self):
                self.assertEqual(sum_to(10), 55)

            def test_sum_to_0_is_0(self):
                self.assertEqual(sum_to(0), 0)

            def test_negative_number_gives_0(self):
                self.assertEqual(sum_to(-5), 0)
     ''')},
    {"id": "TD2", "func": "letter_grade", "args": "score", "test": src('''
        import unittest
        from solution import letter_grade

        # A score from 0 to 100 becomes a letter:
        #   90 or more -> "A",  80 to 89 -> "B",  70 to 79 -> "C",
        #   60 to 69   -> "D",  less than 60 -> "F"


        class TestLetterGrade(unittest.TestCase):
            def test_95_is_A(self):
                self.assertEqual(letter_grade(95), "A")

            def test_90_is_A(self):
                self.assertEqual(letter_grade(90), "A")

            def test_89_is_B(self):
                self.assertEqual(letter_grade(89), "B")

            def test_75_is_C(self):
                self.assertEqual(letter_grade(75), "C")

            def test_60_is_D(self):
                self.assertEqual(letter_grade(60), "D")

            def test_59_is_F(self):
                self.assertEqual(letter_grade(59), "F")

            def test_0_is_F(self):
                self.assertEqual(letter_grade(0), "F")
     ''')},
]

# ---------------------------------------------------------------- unit tests: the function is given, the student writes the tests
UNIT_TEXT = bi(
    "The function `{func}` already exists. Write its unit tests with `unittest`, with **at least {min_tests} test methods**. "
    "Your tests must all pass on the function; they are then run against **hidden buggy versions** of it, and each bug "
    "they detect earns a point. You have **{tries} attempts**: each click on **Run the tests** uses one.",
    "La fonction `{func}` existe déjà. Écrivez ses tests unitaires avec `unittest`, avec **au moins {min_tests} méthodes de test**. "
    "Vos tests doivent tous passer sur la fonction ; ils sont ensuite lancés sur des **versions boguées cachées** de la "
    "fonction, et chaque bug détecté rapporte un point. Vous avez **{tries} essais** : chaque clic sur **Lancer les tests** en utilise un.")

# The mutants are buggy copies of the function, made by replacing `find` with `replace` in the source.
UNIT = [
    {"id": "UT1", "module": "loans", "func": "can_borrow",
     "source": src('''
        def can_borrow(books_on_loan, has_unpaid_fees):
            """Return True if a student can borrow one more book.

            A student can have at most 3 books on loan at the same time,
            and cannot borrow anything while they have unpaid late fees.
            """
            if has_unpaid_fees:
                return False
            return books_on_loan < 3
     '''),
     "doc_fr": ("Renvoie True si un étudiant peut emprunter un livre de plus.\n\n"
                "    Un étudiant peut avoir au plus 3 livres en prêt en même temps,\n"
                "    et ne peut rien emprunter tant qu'il a des pénalités de retard impayées.\n    "),
     "starter": src('''
        import unittest
        from loans import can_borrow


        class TestCanBorrow(unittest.TestCase):
            def test_one_book_and_no_fees_can_borrow(self):
                self.assertTrue(can_borrow(1, False))

            # Add your tests here.
     '''),
     # (what the bug breaks, hint shown while it is not caught, find, replace)
     "mutants": [
         (bi("a student with 3 books cannot borrow a 4th one", "un étudiant qui a 3 livres ne peut pas en emprunter un 4e"),
          bi("Test a student who already has exactly 3 books.", "Testez un étudiant qui a déjà exactement 3 livres."),
          "return books_on_loan < 3", "return books_on_loan <= 3"),
         (bi("a student with 2 books can still borrow", "un étudiant qui a 2 livres peut encore emprunter"),
          bi("Test a student with 2 books on loan.", "Testez un étudiant qui a 2 livres en prêt."),
          "return books_on_loan < 3", "return books_on_loan < 2"),
         (bi("unpaid fees must block borrowing", "des pénalités impayées doivent bloquer l'emprunt"),
          bi("Test a student who has unpaid fees.", "Testez un étudiant qui a des pénalités impayées."),
          "if has_unpaid_fees:", "if False:"),
         (bi("a student with no book on loan can borrow", "un étudiant sans aucun livre en prêt peut emprunter"),
          bi("Test a student with 0 books on loan.", "Testez un étudiant qui a 0 livre en prêt."),
          "return books_on_loan < 3", "return 0 < books_on_loan < 3"),
     ]},
]

# ---------------------------------------------------------------- configuration
PORT = int(os.environ.get("PORT", "3000"))
# Real path of the script, from sys.argv: it is relaunched to run the students' code.
SCRIPT = os.path.abspath(sys.argv[0])
HERE = os.path.dirname(SCRIPT)
RESULTS = os.path.join(HERE, "results.json")
SESSIONS = os.path.join(HERE, "sessions.json")
EXAM_MINUTES = int(os.environ.get("EXAM_MINUTES", "120"))
GRACE_S = 120          # after the deadline: still accepted for this long, then flagged "late"
RUN_TIMEOUT_S = 20     # generous: on some Windows machines starting Python alone can take several seconds
MAX_TRIES = 10
TDD_POINTS = 5         # passed at attempt 1, 2, then 3 or later -> 5, 4, 3 points
TDD_MIN_PASS = 3       # any pass is worth more than the partial credit (at most 2 points)
UNIT_MIN_TESTS = 3
TEACHER_KEY = os.environ.get("TEACHER_KEY") or secrets.token_urlsafe(9)
LANGS = ("en", "fr")


class ExamError(Exception):
    """An error shown to the student, in both languages."""
    MESSAGES = {
        "name_missing": ("enter your name", "entrez votre nom"),
        "name_long": ("name too long", "nom trop long"),
        "already_submitted": ("an exam has already been submitted under this name: ask the supervisor",
                              "un examen a déjà été rendu sous ce nom : adressez-vous au surveillant"),
        "unknown_session": ("unknown session", "session inconnue"),
        "unknown_question": ("unknown question", "question inconnue"),
        "no_code": ("write your code first", "écrivez d'abord votre code"),
        "submitted": ("the exam has already been submitted", "l'examen a déjà été rendu"),
        "time_up": ("the time is up", "le temps est écoulé"),
    }

    def __init__(self, key, status=400):
        super().__init__(key)
        self.text = bi(*self.MESSAGES[key])
        self.status = status


# ---------------------------------------------------------------- bank
GROUP_PART = {group: part for group, part, _ in MIX}
POOL = []
for q in CHOICE:
    text_fr, options_fr = CHOICE_FR[q["id"]]
    options_fr = options_fr or q["options"]
    assert len(options_fr) == len(q["options"]), f"{q['id']}: French options do not match"
    POOL.append(dict(q, kind="choice", part=GROUP_PART[q["group"]],
                     text=bi(q["text"], text_fr), options=bi(q["options"], options_fr)))
for q in TDD:
    POOL.append(dict(q, kind="tdd", group=q.get("group", "tdd"), part=GROUP_PART[q.get("group", "tdd")],
                     text={lang: TDD_TEXT[lang].format(func=q["func"], tries=MAX_TRIES) for lang in LANGS},
                     max=TDD_POINTS,
                     starter=f"def {q['func']}({q['args']}):\n    ...\n",
                     n_tests=len(re.findall(r"^\s+def test_", q["test"], re.M))))
for q in UNIT:
    mutants = []
    for label, hint, find, replace in q["mutants"]:
        assert find in q["source"], f"{q['id']}: mutant '{label['en']}' does not apply"
        mutants.append({"label": label, "hint": hint, "source": q["source"].replace(find, replace, 1)})
    before, doc, after = q["source"].split('"""', 2)
    POOL.append(dict(q, kind="unit", group="unit", part=GROUP_PART["unit"], mutants=mutants, max=1 + len(mutants),
                     text={lang: UNIT_TEXT[lang].format(func=q["func"], tries=MAX_TRIES, min_tests=UNIT_MIN_TESTS)
                           for lang in LANGS},
                     source_fr=f'{before}"""{q["doc_fr"]}"""{after}'))
BY_ID = {q["id"]: q for q in POOL}


def now_iso(t=None):
    return datetime.fromtimestamp(t or time.time(), timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def rules_html():
    """The parts of the exam on the start page, in both languages (CSS shows the current one)."""
    words = {"en": ("questions", "TDD exercise{s}", "unit test exercise{s}", "Part", "about {} min"),
             "fr": ("questions", "exercice{s} TDD", "exercice{s} de tests unitaires", "Partie", "environ {} min")}
    rows = []
    for part, (title, minutes) in PARTS.items():
        counts = {}
        for group, p, count in MIX:
            if p == part:
                kind = next(q["kind"] for q in POOL if q["group"] == group)
                counts[kind] = counts.get(kind, 0) + count
        for lang in LANGS:
            questions, tdd, unit, part_word, about = words[lang]
            what = []
            if counts.get("choice"):
                what.append(f"{counts['choice']} {questions}")
            if counts.get("tdd"):
                what.append(f"{counts['tdd']} {tdd.format(s='s' if counts['tdd'] > 1 else '')}")
            if counts.get("unit"):
                what.append(f"{counts['unit']} {unit.format(s='s' if counts['unit'] > 1 else '')}")
            rows.append(f'<li data-lang="{lang}"><span><strong>{part_word} {part}</strong> · {html.escape(title[lang])}</span>'
                        f'<span class="muted">{" + ".join(what)} · {about.format(minutes)}</span></li>')
    return "".join(rows)


# ---------------------------------------------------------------- running the students' code
def run_unittest(files, subject, tests):
    """Write `files` to a temporary folder, then import `subject` and run the unittest module `tests`
    in a separate process with a time limit. Returns {"loaded", "error", "results": [{name, ok, msg}]}."""
    folder = tempfile.mkdtemp(prefix="exam-")
    try:
        for fname, text in files.items():
            with open(os.path.join(folder, fname), "w", encoding="utf-8") as f:
                f.write(text)
        with open(os.path.join(folder, "job.json"), "w", encoding="utf-8") as f:
            json.dump({"subject": subject, "tests": tests, "files": list(files)}, f)
        # Packaged program (PyInstaller): the executable calls itself with just "--run".
        # Plain script: -E -s to ignore the environment and the user site-packages.
        if getattr(sys, "frozen", False):
            cmd = [sys.executable, "--run", folder]
        else:
            cmd = [sys.executable, "-E", "-s", SCRIPT, "--run", folder]
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=RUN_TIMEOUT_S, cwd=folder)
            lines = p.stdout.strip().splitlines()
            if lines:
                return json.loads(lines[-1])
            error = bi("the code could not be run", "le code n'a pas pu être exécuté")
        except subprocess.TimeoutExpired:
            error = bi("time limit exceeded (infinite loop?)", "temps limite dépassé (boucle infinie ?)")
        except (json.JSONDecodeError, OSError):
            error = bi("the code could not be run", "le code n'a pas pu être exécuté")
        return {"loaded": False, "error": error, "results": []}
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def limit_resources():
    try:
        import resource
    except ImportError:  # Windows: only the subprocess time limit applies
        return
    try:
        resource.setrlimit(resource.RLIMIT_CPU, (5, 5))
    except (ValueError, OSError):
        pass
    for limit in ("RLIMIT_AS", "RLIMIT_DATA"):
        try:
            resource.setrlimit(getattr(resource, limit), (512 * 1024 * 1024,) * 2)
        except (ValueError, OSError, AttributeError):
            pass


def describe(exc, files):
    if isinstance(exc, SyntaxError):
        return f"SyntaxError in {os.path.basename(exc.filename or '?')}, line {exc.lineno}: {exc.msg}"
    if isinstance(exc, SystemExit):
        return bi('the file stops Python when it is imported: put unittest.main() under  if __name__ == "__main__":',
                  'le fichier arrête Python quand il est importé : placez unittest.main() sous  if __name__ == "__main__":')
    frames = [f for f in traceback.extract_tb(exc.__traceback__) if os.path.basename(f.filename) in files]
    where = f" ({os.path.basename(frames[-1].filename)}, line {frames[-1].lineno})" if frames else ""
    return f"{type(exc).__name__}: {exc}"[:300] + where


class Collect(unittest.TestResult):
    """Keeps one line per test: its name, whether it passed, and the last line of the error."""

    def __init__(self):
        super().__init__()
        self.items = []

    def _add(self, test, ok, err=None):
        msg = None
        if err is not None:
            lines = self._exc_info_to_string(err, test).strip().splitlines()
            msg = lines[-1][:300] if lines else "failed"
        self.items.append({"name": getattr(test, "_testMethodName", str(test)), "ok": ok, "msg": msg})

    def addSuccess(self, test):
        self._add(test, True)

    def addFailure(self, test, err):
        self._add(test, False, err)

    def addError(self, test, err):
        self._add(test, False, err)

    def addSubTest(self, test, subtest, err):
        if err is not None:
            self._add(test, False, err)


def run_job(folder):
    """Grading mode, in the subprocess started by run_unittest: prints one line of JSON."""
    limit_resources()
    sys.dont_write_bytecode = True
    with open(os.path.join(folder, "job.json"), encoding="utf-8") as f:
        job = json.load(f)
    sys.path.insert(0, folder)
    files = set(job["files"])
    sink = io.StringIO()
    try:
        with redirect_stdout(sink), redirect_stderr(sink):
            importlib.import_module(job["subject"])
            module = importlib.import_module(job["tests"])
    except BaseException as exc:  # syntax error, or a crash while importing: nothing can run
        print(json.dumps({"loaded": False, "error": describe(exc, files), "results": []}))
        return
    result = Collect()
    with redirect_stdout(sink), redirect_stderr(sink):
        unittest.defaultTestLoader.loadTestsFromModule(module).run(result)
    print(json.dumps({"loaded": True, "results": result.items}))


# ---------------------------------------------------------------- sessions
_lock = threading.Lock()   # guards SESS, sessions.json and results.json
_run_locks = {}            # one per session: attempts and submission of a session run one at a time


def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return default


def write_json(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


SESS = load_json(SESSIONS, {})


def save_sessions():  # caller holds _lock
    write_json(SESSIONS, SESS)


def run_lock(sid):
    with _lock:
        return _run_locks.setdefault(sid, threading.RLock())


def new_session(name, lang):
    chosen, perms = [], {}
    for group, _, count in MIX:
        pool = [q for q in POOL if q["group"] == group]
        picked = random.sample(pool, min(count, len(pool)))
        if group in KEEP_ORDER:  # context diagram before container diagram; TDD from easiest to hardest
            picked.sort(key=pool.index)
        chosen += picked
    for q in chosen:
        if q["kind"] == "choice":  # options are shuffled per student
            perm = list(range(len(q["options"]["en"])))
            random.shuffle(perm)
            perms[q["id"]] = perm
    now = time.time()
    return {"id": secrets.token_urlsafe(12), "name": name, "lang": lang, "started": now,
            "deadline": now + EXAM_MINUTES * 60, "questions": [q["id"] for q in chosen], "perms": perms,
            "tdd": {}, "draft": {}, "submitted": None, "summary": None}


def start_session(name, lang):
    name = " ".join(str(name or "").split())
    lang = lang if lang in LANGS else "en"
    if not name:
        raise ExamError("name_missing")
    if len(name) > 80:
        raise ExamError("name_long")
    with _lock:
        for s in SESS.values():
            if s["name"].casefold() == name.casefold():
                if s["submitted"]:
                    raise ExamError("already_submitted")
                return s  # same name: back to the exam already started, same timer
        s = new_session(name, lang)
        SESS[s["id"]] = s
        save_sessions()
    return s


def get_session(sid):
    s = SESS.get(sid) if isinstance(sid, str) else None
    if s is None:
        raise ExamError("unknown_session", 404)
    return s


def solved(q, t):
    """A TDD attempt is solved when it passes; a unit test attempt when it also has every point."""
    return t["passed"] and (q["kind"] == "tdd" or t["points"] >= q["max"])


def tdd_state(sess, qid):
    st = sess["tdd"].get(qid) or {"tries": []}
    passed = any(solved(BY_ID[qid], t) for t in st["tries"])
    return st, passed, passed or len(st["tries"]) >= MAX_TRIES


def public_try(q, t, locked):
    out = {k: t[k] for k in ("passed", "ok", "total", "error", "results")}
    if q["kind"] == "unit":
        # A bug is described once it is caught or the exercise is over; before that only a hint is shown.
        out.update(points=t["points"], few=t["total"] < UNIT_MIN_TESTS,
                   bugs=[{"caught": c, "label": m["label"] if c or locked else None, "hint": None if c else m["hint"]}
                         for c, m in zip(t["bugs"], q["mutants"])])
    return out


def public(q, sess):
    """A question as the browser receives it: every text in both languages, never the answer."""
    out = {"id": q["id"], "kind": q["kind"], "part": q["part"], "text": q["text"]}
    if q["kind"] == "choice":
        perm = sess["perms"][q["id"]]
        out["options"] = {lang: [q["options"][lang][i] for i in perm] for lang in LANGS}
        out["figure"] = q.get("figure")
        out["code"] = q.get("code")
    else:
        st, passed, locked = tdd_state(sess, q["id"])
        out.update(starter=q["starter"], max=q["max"], max_tries=MAX_TRIES, passed=passed, locked=locked,
                   attempts=[public_try(q, t, locked) for t in st["tries"]])
        if q["kind"] == "tdd":
            out["test"] = q["test"]
        else:
            out.update(module=q["module"], source=bi(q["source"], q["source_fr"]))
    return out


def known_questions(sess):
    """The session's questions; one started on an older version may still hold a removed question."""
    return [qid for qid in sess["questions"] if qid in BY_ID]


def payload(sess):
    if sess["submitted"]:
        return {"submitted": True, "summary": sess["summary"]}
    return {"session": sess["id"], "name": sess["name"], "deadline": int(sess["deadline"] * 1000),
            "now": int(time.time() * 1000), "parts": {p: title for p, (title, _) in PARTS.items()},
            "questions": [public(BY_ID[i], sess) for i in known_questions(sess)], "draft": sess.get("draft") or {}}


def save_draft(sess, answers):
    if sess["submitted"] or not isinstance(answers, dict):
        return
    with _lock:
        sess["draft"] = answers
        save_sessions()


def try_tdd(q, code):
    """The given test against the student's function."""
    r = run_unittest({"solution.py": code, "test_given.py": q["test"]}, "solution", "test_given")
    results = r.get("results") or []
    ok = sum(1 for x in results if x.get("ok"))
    total = len(results) if r.get("loaded") else q["n_tests"]
    return {"passed": bool(r.get("loaded")) and total > 0 and ok == total, "ok": ok, "total": total,
            "error": None if r.get("loaded") else r.get("error"), "results": results}


def redefines(source, func):
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return False
    return any(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == func for n in tree.body)


def try_unit(q, code):
    """The student's tests against the function, then against each buggy version."""
    module = q["module"]

    def run(source):
        return run_unittest({module + ".py": source, "test_student.py": code}, module, "test_student")

    r = run(q["source"])
    results = r.get("results") or []
    ok = sum(1 for x in results if x.get("ok"))
    passed = bool(r.get("loaded")) and bool(results) and ok == len(results)
    error = None if r.get("loaded") else r.get("error")
    if r.get("loaded") and not results:
        error = bi("no test found: test methods must start with test_ in a class that inherits from unittest.TestCase",
                   "aucun test trouvé : les méthodes de test doivent commencer par test_, dans une classe qui hérite "
                   "de unittest.TestCase")
    elif redefines(code, q["func"]):
        passed = False
        error = bi(f"your test file defines {q['func']} itself: import it with  from {module} import {q['func']}",
                   f"votre fichier de test définit {q['func']} lui-même : importez-la avec  from {module} import {q['func']}")
    bugs = []
    for m in q["mutants"]:
        caught = False
        if passed:
            b = run(m["source"])
            caught = not b.get("loaded") or any(not x["ok"] for x in b.get("results") or [])
        bugs.append(caught)
    points = int(passed and len(results) >= UNIT_MIN_TESTS) + sum(bugs)
    return {"passed": passed, "ok": ok, "total": len(results), "error": error, "results": results, "bugs": bugs,
            "points": points}


def attempt(sess, qid, code, final=False):
    q = BY_ID.get(qid)
    if q is None or q["kind"] == "choice" or qid not in sess["questions"]:
        raise ExamError("unknown_question")
    if not isinstance(code, str) or not code.strip():
        raise ExamError("no_code")
    if not final:
        if sess["submitted"]:
            raise ExamError("submitted")
        if time.time() > sess["deadline"] + GRACE_S:
            raise ExamError("time_up")
    with run_lock(sess["id"]):
        _, _, locked = tdd_state(sess, qid)
        if not locked:
            t = (try_tdd if q["kind"] == "tdd" else try_unit)(q, code[:50000])
            t.update(code=code[:50000], at=now_iso())
            with _lock:
                sess["tdd"].setdefault(qid, {"tries": []})["tries"].append(t)
                save_sessions()
    st, passed, locked = tdd_state(sess, qid)
    return {"attempts": [public_try(q, t, locked) for t in st["tries"]], "passed": passed, "locked": locked}


# ---------------------------------------------------------------- grading
def grade_choice(q, a, perm):
    choice = a.get("choice")
    orig = perm[choice] if isinstance(choice, int) and 0 <= choice < len(perm) else None
    ok = orig == q["correct"]
    return {"points": int(ok), "max": 1,
            "given": None if orig is None else q["options"]["en"][orig], "expected": q["options"]["en"][q["correct"]]}


def grade_tdd(q, sess, a):
    code = a.get("text") if isinstance(a.get("text"), str) else ""
    st, _, locked = tdd_state(sess, q["id"])
    # Code never run, or changed since the last attempt: it is run once more, as an attempt.
    if not locked and code.strip() and q["starter"].strip() != code.strip() \
            and (not st["tries"] or st["tries"][-1]["code"] != code):
        attempt(sess, q["id"], code, final=True)
        st, _, _ = tdd_state(sess, q["id"])
    if q["kind"] == "unit":
        points = max((t["points"] for t in st["tries"]), default=0)
    else:
        points = 0
        for k, t in enumerate(st["tries"]):
            if t["passed"]:
                points = max(TDD_MIN_PASS, TDD_POINTS - k)
                break
        else:  # never passed: up to 2 points for a function that passes most of the tests
            points = int(2 * max((t["ok"] / t["total"] for t in st["tries"] if t["total"]), default=0))
    return {"points": points, "max": q["max"], "attempts": st["tries"]}


def grade(sess, answers, lang):
    answers = answers if isinstance(answers, dict) else {}
    details = []
    for n, qid in enumerate(known_questions(sess), 1):
        q = BY_ID[qid]
        a = answers.get(qid) if isinstance(answers.get(qid), dict) else {}
        d = {"n": n, "id": qid, "part": q["part"], "kind": q["kind"], "question": q["text"]["en"]}
        if q["kind"] == "choice":
            d.update(grade_choice(q, a, sess["perms"][qid]))
        else:
            d.update(grade_tdd(q, sess, a))
        details.append(d)
    parts = {p: [sum(d["points"] for d in details if d["part"] == p), sum(d["max"] for d in details if d["part"] == p)]
             for p in PARTS}
    now = time.time()
    return {"name": sess["name"], "session": sess["id"], "lang": lang if lang in LANGS else sess.get("lang", "en"),
            "started": now_iso(sess["started"]), "submitted": now_iso(now), "late": now > sess["deadline"] + GRACE_S,
            "score": sum(d["points"] for d in details), "total": sum(d["max"] for d in details),
            "parts": parts, "questions": details}


def summary(entry):
    """What the student sees: points per question, never the expected answers."""
    return {"name": entry["name"], "score": entry["score"], "total": entry["total"], "parts": entry["parts"],
            "details": [{"n": d["n"], "part": d["part"], "kind": d["kind"], "points": d["points"], "max": d["max"]}
                        for d in entry["questions"]]}


def submit(sess, answers, lang=None):
    with run_lock(sess["id"]):
        if sess["submitted"]:
            return sess["summary"]
        entry = grade(sess, answers, lang)
        with _lock:
            results = load_json(RESULTS, [])
            results.append(entry)
            write_json(RESULTS, results)
            sess["submitted"] = entry["submitted"]
            sess["summary"] = summary(entry)
            save_sessions()
        return sess["summary"]


def sweeper():
    """Submits, from the last saved draft, the exams whose time is over but that nobody submitted."""
    while True:
        time.sleep(30)
        with _lock:
            expired = [s for s in SESS.values() if not s["submitted"] and time.time() > s["deadline"] + GRACE_S]
        for s in expired:
            try:
                submit(s, s.get("draft") or {})
            except Exception as e:  # keep sweeping the others
                print(f"automatic submission failed for {s['name']}: {e}", file=sys.stderr)


def results_csv():
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["name", "language", "started", "submitted", "late", "score", "total"] + [f"part {p}" for p in PARTS])
    for r in load_json(RESULTS, []):
        w.writerow([r["name"], r.get("lang", ""), r["started"], r["submitted"], "yes" if r["late"] else "", r["score"],
                    r["total"]] + [f"{r['parts'][p][0]}/{r['parts'][p][1]}" for p in PARTS])
    return "﻿" + out.getvalue()  # BOM so that Excel reads UTF-8


# ---------------------------------------------------------------- server
PAGE = INDEX_HTML.replace("__RULES__", rules_html()).replace("__MINUTES__", str(EXAM_MINUTES)).encode("utf-8")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):  # silent
        pass

    def send(self, status, data, ctype):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def send_json(self, status, body):
        self.send(status, json.dumps(body, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def teacher(self, query):
        key = (query.get("key") or [""])[0]
        return hmac.compare_digest(key.encode(), TEACHER_KEY.encode())

    def do_GET(self):
        url = urllib.parse.urlsplit(self.path)
        query = urllib.parse.parse_qs(url.query)
        try:
            if url.path == "/":
                self.send(200, PAGE, "text/html; charset=utf-8")
            elif url.path == "/api/session":
                self.send_json(200, payload(get_session((query.get("id") or [""])[0])))
            elif url.path in ("/api/results", "/results.csv"):
                if not self.teacher(query):
                    return self.send_json(403, {"error": "teacher key required"})
                if url.path == "/results.csv":
                    self.send(200, results_csv().encode("utf-8"), "text/csv; charset=utf-8")
                else:
                    self.send_json(200, load_json(RESULTS, []))
            else:
                self.send_json(404, {"error": "not found"})
        except ExamError as e:
            self.send_json(e.status, {"error": e.text})

    def do_POST(self):
        path = urllib.parse.urlsplit(self.path).path
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length > 1_000_000:
                raise ValueError("request too large")
            body = json.loads(self.rfile.read(length) or b"{}")
            if not isinstance(body, dict):
                raise ValueError("bad request")
            if path == "/api/start":
                self.send_json(200, payload(start_session(body.get("name"), body.get("lang"))))
            elif path == "/api/save":
                save_draft(get_session(body.get("session")), body.get("answers"))
                self.send_json(200, {"ok": True})
            elif path == "/api/attempt":
                self.send_json(200, attempt(get_session(body.get("session")), body.get("id"), body.get("code")))
            elif path == "/api/submit":
                self.send_json(200, submit(get_session(body.get("session")), body.get("answers"), body.get("lang")))
            else:
                self.send_json(404, {"error": "not found"})
        except ExamError as e:
            self.send_json(e.status, {"error": e.text})
        except (ValueError, TypeError, json.JSONDecodeError) as e:
            self.send_json(400, {"error": str(e)})


def local_ip():
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("10.255.255.255", 1))  # no packet is sent; this only picks the outgoing interface
            return s.getsockname()[0]
    except OSError:
        return "this-computer"


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == "--run":
        run_job(sys.argv[2])
        return
    threading.Thread(target=sweeper, daemon=True).start()
    server = ThreadingHTTPServer(("", PORT), Handler)
    ip = local_ip()
    total = sum(count * next(q.get("max", 1) for q in POOL if q["group"] == group) for group, _, count in MIX)
    print(f"Exam ({EXAM_MINUTES} min, {sum(c for _, _, c in MIX)} questions, {total} points, English and French)")
    print(f"  students : http://{ip}:{PORT}")
    print(f"  results  : http://{ip}:{PORT}/results.csv?key={TEACHER_KEY}")
    print(f"  files    : {RESULTS}, {SESSIONS}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
