# Guided recording: run from PowerShell with ./demo.ps1.
# Suggested timing totals five minutes. Read the notes before recording;
# explain the output in your own words rather than reading every transition.
Push-Location $PSScriptRoot
try {
    Write-Host '0:00-0:30 | Introduce the goal: explain regex -> NFA -> DFA -> minimized DFA.'
    Write-Host 'All constructions are implemented here; no automata library runs the application.'
    Read-Host 'Press Enter for a small Thompson-construction example'
    python -m automaton_visualizer 'a|b' --stage nfa --steps --trace a --trace ab
    Write-Host '0:30-1:20 | Explain epsilon branching, active state sets, and whole-word matching.'
    Read-Host 'Press Enter for subset construction'
    python -m automaton_visualizer 'a|b' --stage dfa --steps --trace a --trace ab
    Write-Host '1:20-2:15 | Each DFA state is an NFA subset; the empty subset is a rejecting trap.'
    Read-Host 'Press Enter for minimization'
    python -m automaton_visualizer '(a|b)*abb' --stage min --steps --trace aabb --trace aba
    Write-Host '2:15-3:45 | This language ends in abb. Explain 14 -> 5 -> 4 states and merging D0/D2.'
    Write-Host 'Refinement splits blocks when states transition into different blocks. This is Moore-style refinement.'
    Write-Host 'Follow the accepting and rejecting traces; all three machines agree.'
    Read-Host 'Press Enter for empty input and verification'
    python -m automaton_visualizer 'a*' --stage min --trace= --trace aaa --trace b
    python -m unittest discover -s tests -v
    Write-Host '3:45-5:00 | Empty input is accepted by a*. Unknown symbols reject.'
    Write-Host 'Explain bounded regex comparisons plus exact DFA equivalence/minimality checks on tested machines.'
    Write-Host 'Limits: small regex grammar, potentially exponential determinization, no user study or automata-lib validation.'
    Write-Host 'Close with what the construction and tracing helped you understand. Acknowledge Codex assistance.'
} finally {
    Pop-Location
}
