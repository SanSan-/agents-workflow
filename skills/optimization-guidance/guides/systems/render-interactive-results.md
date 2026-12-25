# Keep interactive results responsive

Use this when a UI recomputes, transfers, or redraws more work than a user action requires.

## Start with the platform guidance

For browser interfaces, HTML, CSS, and client-side JavaScript, apply the installed [Modern Web Guidance](https://developer.chrome.com/docs/modern-web-guidance) skill before implementation. Search for each implied interaction or platform capability, retrieve the matching guides, and respect browser targets and fallbacks. Follow the installed skill's current search instructions. If unavailable, state the gap and consult primary documentation for the actual feature. For native interfaces use the platform's own guidance.

## Follow one interaction to a visible result

For a search box, count requests per edit, rows returned, items recomputed, nodes changed, and time until the updated list is usable. An index can make the lookup fast while rendering thousands of invisible rows still dominates the interaction.

```text
when a new filter is requested:
    assign a new generation
    cancel superseded work when safe
    compute or request the needed rows
    publish only if the generation is still current
```

Checking the generation prevents stale display. It does not reclaim work already spent. Bound in-flight requests. Debounce only when delaying intermediate results is acceptable.

- **DO** reuse stable derived values and batch compatible layout reads and writes. Consider partial rendering when offscreen content dominates.
- **DO** preserve focus, keyboard navigation, announcements, selection, and findability. Provide the required compatible path when a platform feature is missing.
- **DON'T** move a computation to a worker without pricing startup, transfer, cancellation, and peak copies. Repeating a full scan on every edit can remain costly away from the main thread.

**Verify** rapid input, an old response arriving last, a slow device, long lists, and the least capable supported browser. Measure the entire interaction as well as script, layout, paint, and network time. For the web, distinguish loading, interaction latency, and visual stability using [Web Vitals](https://web.dev/articles/vitals).
