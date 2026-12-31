"""One-line purpose of every page: what it is, and what the visitor can do there.

Used by tools/apply_site_nav.py to render the same guidance strip under the
section tabs on every page.
"""

ICONS = {
    "chain": '<circle cx="5" cy="12" r="2.5"/><circle cx="12" cy="12" r="2.5"/><circle cx="19" cy="12" r="2.5"/><path d="M7.5 12h2M14.5 12h2"/>',
    "map": '<path d="M3 6l6-2 6 2 6-2v14l-6 2-6-2-6 2z"/><path d="M9 4v14M15 6v14"/>',
    "note": '<path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5M9 13h7M9 17h5"/>',
    "board": '<rect x="3" y="4" width="5" height="16" rx="1"/><rect x="10" y="4" width="5" height="11" rx="1"/><rect x="17" y="4" width="4" height="7" rx="1"/>',
    "book": '<path d="M4 5c3-1 6-1 8 1 2-2 5-2 8-1v14c-3-1-6-1-8 1-2-2-5-2-8-1z"/><path d="M12 6v14"/>',
    "question": '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.6.3-1 .8-1 1.5V14M12 17v.5"/>',
    "graph": '<circle cx="6" cy="6" r="2"/><circle cx="18" cy="7" r="2"/><circle cx="12" cy="18" r="2"/><path d="M8 6.5l8 .5M7 8l4 8M17 9l-4 7"/>',
    "lab": '<path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 2 3h10a2 2 0 0 0 2-3l-5-9V3"/><path d="M7 15h10"/>',
    "flow": '<rect x="3" y="4" width="6" height="5" rx="1"/><rect x="15" y="15" width="6" height="5" rx="1"/><path d="M6 9v4a2 2 0 0 0 2 2h7"/>',
    "send": '<path d="M4 12l16-8-6 16-2-6z"/><path d="M12 14l8-10"/>',
    "people": '<circle cx="9" cy="8" r="3"/><circle cx="17" cy="9" r="2.5"/><path d="M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6M15 20c0-2 1-4 3-4.5"/>',
    "doc": '<path d="M6 3h12v18H6z"/><path d="M9 8h6M9 12h6M9 16h4"/>',
    "check": '<circle cx="12" cy="12" r="9"/><path d="M8 12l3 3 5-6"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5v.5"/>',
}

# page: (icon, what this page is, what you can do here)
PURPOSE = {
    "logic-chain.html": ("chain", "The whole argument of the paper as one route, from assumptions to measurable numbers.", "Click any box to see if it is proved, conditional or open, and which experiment tests it."),
    "control-center.html": ("map", "Every research track and the exact result each one is missing.", "Pick a track and see its progress and how to contribute."),
    "notes.html": ("note", "The research notes behind the chain, linked like an Obsidian vault.", "Follow links between notes; see what each note connects to."),
    "roadmap.html": ("board", "Milestones and the live work board.", "See what is being worked on now and what comes next."),
    "research.html": ("book", "The theory in short cards: what the model assumes and what it builds.", "Open a card for the full statement and its status."),
    "research-briefs.html": ("doc", "Short, checkable research briefs.", "Pick a brief and verify one claim."),
    "open-problems.html": ("question", "Seven open problems that would move the model forward.", "Open a problem to see its assumptions and how to attack it."),
    "knowledge.html": ("graph", "Reviewed definitions, theorems and how they depend on each other.", "Filter by type and follow the dependencies."),
    "terminology.html": ("book", "Key terms with Japanese, Russian and German search words.", "Find the English record for a term you searched in another language."),
    "lab.html": ("lab", "Interactive calculations: how forces and gravity arise, and what each branch predicts.", "Change the inputs and watch the result update."),
    "challenges.html": ("question", "Bounded tasks you can take on now.", "Choose a challenge and open it on GitHub."),
    "projects.html": ("board", "The research projects and their scope.", "See each project's status and evidence."),
    "for-researchers.html": ("send", "Starter tasks, open problems and how contributions are credited.", "Pick a task with a stated time and done-condition."),
    "contribute.html": ("send", "How the project fits together and how to submit a proof, calculation or correction.", "Pick a target, open the form, and pass the automatic check."),
    "community.html": ("people", "Where discussion happens.", "Ask a question or join a discussion on GitHub."),
    "publications.html": ("doc", "The preprint, Lean archive and how to cite them.", "Open or cite the exact version you used."),
    "verification.html": ("check", "What has been machine-checked and what has not.", "See the scope of each check and reproduce it."),
    "research-record.html": ("graph", "How papers, releases and related work connect over time, and who cites them.", "Follow the version history, relationships and citations."),
    "priority-record.html": ("clock", "When each idea first became public, with third-party dates and DOIs.", "Check a date yourself and cite the version you used."),
    "connections.html": ("graph", "Experiments and new papers related to our predictions.", "See who is testing what, refreshed weekly."),
    "updates.html": ("clock", "Dated log of releases and changes.", "Check what changed and when."),
    "about.html": ("info", "Who runs the initiative and how.", "Read the scope and contact routes."),
    "hilbert-polya.html": ("doc", "The Hilbert–Pólya operator from the torus-node model.", "See the argument in five steps and check a result."),
    "author.html": ("info", "Who wrote the work and what it covers.", "Browse every paper and code record by area and year."),
}
