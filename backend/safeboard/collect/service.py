"""Wires the real readers to the blocker collector and saves the record."""
from safeboard import config
from safeboard.collect import blockers, runs
from safeboard.collect.github import BlockerReader as GitHubReader
from safeboard.collect.paperclip import BlockerReader as PaperclipReader
from safeboard.probe import settings


def run_collection(trigger):
    record = blockers.collect(PaperclipReader(), GitHubReader(), config.REPOS, settings.load(), trigger)
    runs.save(record)
    return record


def start(trigger):
    """Background start for the page opening and the "Yenile" button. One run at a time."""
    return blockers.start_once(trigger, run_collection)
