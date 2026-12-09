import marimo

__generated_with = "0.26.1"
app = marimo.App(
    width="medium",
    app_title="freeCodeCamp Python Solutions — Telemetry UI",
    css_file="telemetry.css",
    html_head_file="head.html",
)


@app.cell
async def _():
    import html
    import importlib
    import sys
    import marimo as mo

    # Dynamically bootstrap the local wheel in Pyodide so Marimo's static
    # AST import scanner never tries to fetch local packages from PyPI.
    if sys.platform == "emscripten":
        import micropip

        _wheel_url = str(
            mo.notebook_location()
            / "public"
            / "wheels"
            / "fcc_showcase-0.1.0-py3-none-any.whl"
        )
        await micropip.install(_wheel_url)
        importlib.invalidate_caches()

    registry = importlib.import_module("showcase_core.registry")
    adapters = importlib.import_module("showcase_core.adapters")
    return adapters, html, mo, registry


@app.cell
def _(mo, registry):
    solutions = registry.discover_solutions()
    _ready_count = sum(1 for s in solutions if s.status == "ready")
    _wip_count = len(solutions) - _ready_count
    _total_count = len(solutions)

    _header_html = f"""
    <header class="tm-header">
      <h1 class="tm-title">freeCodeCamp Python Solutions</h1>
      <p class="tm-subtitle">
        Interactive demos powered directly by the repository's Python modules,
        running live in your browser.
      </p>
    </header>
    <section aria-label="Project Metrics" class="tm-kpi-grid">
      <div class="tm-kpi-card">
        <span class="tm-kpi-label">Interactive Demos</span>
        <div class="tm-kpi-row">
          <span class="tm-kpi-value">{_ready_count}</span>
          <span class="tm-badge-cyan">ACTIVE</span>
        </div>
      </div>
      <div class="tm-kpi-card">
        <span class="tm-kpi-label">Coming Soon</span>
        <div class="tm-kpi-row">
          <span class="tm-kpi-value">{_wip_count}</span>
          <span class="tm-badge-muted">QUEUED</span>
        </div>
      </div>
      <div class="tm-kpi-card">
        <span class="tm-kpi-label">Total Tracked</span>
        <div class="tm-kpi-row">
          <span class="tm-kpi-value">{_total_count}</span>
          <span class="tm-badge-magenta">MODULES</span>
        </div>
      </div>
    </section>
    """

    _option_map = {
        f"{s.title} ({'Ready' if s.status == 'ready' else 'Coming Soon'})": s.slug
        for s in solutions
    }
    _first_label = next(iter(_option_map))
    solution_picker = mo.ui.dropdown(
        options=_option_map,
        value=_first_label,
        label="Choose a project",
        full_width=True,
    )

    mo.vstack([mo.Html(_header_html), solution_picker], gap=0.75)
    return solution_picker, solutions


@app.cell
def _(html, mo, solution_picker, solutions):
    selected_slug = solution_picker.value
    selected_entry = next(
        (s for s in solutions if s.slug == selected_slug),
        solutions[0],
    )
    _title = html.escape(selected_entry.title)
    _slug_file = html.escape(f"{selected_entry.slug}.py")
    _summary = html.escape(selected_entry.summary)

    mo.Html(
        f"""
        <div class="tm-card-top">
          <div class="tm-card-header">
            <div class="tm-card-title-row">
              <h2 class="tm-card-title">{_title}</h2>
              <span class="tm-file-pill">{_slug_file}</span>
            </div>
            <p class="tm-card-summary">{_summary}</p>
          </div>
        </div>
        """
    )
    return selected_entry, selected_slug


@app.cell
def _(mo, selected_slug):
    # Polygon Area Calculator controls (Step 1: outer shape)
    if selected_slug == "polygon_area":
        shape_radio = mo.ui.radio(
            options=["Rectangle", "Square"],
            value="Rectangle",
            label="Outer shape",
            inline=True,
        )
        _radio_view = mo.Html(f'<div class="tm-card-mid">{shape_radio.text}</div>')
    else:
        shape_radio = None
        _radio_view = None
    _radio_view
    return (shape_radio,)


@app.cell
def _(mo, selected_slug, shape_radio):
    # Polygon Area Calculator controls (Step 2: dimensions)
    if selected_slug == "polygon_area" and shape_radio is not None:
        outer_w = mo.ui.slider(1, 60, value=10, label="Width", show_value=True)
        outer_h = (
            mo.ui.slider(1, 60, value=5, label="Height", show_value=True)
            if shape_radio.value == "Rectangle"
            else None
        )
        inner_w = mo.ui.slider(
            1, 50, value=3, label="Inner rectangle width", show_value=True
        )
        inner_h = mo.ui.slider(
            1, 50, value=2, label="Inner rectangle height", show_value=True
        )
        _outer_sliders = outer_w.text + (
            outer_h.text if outer_h is not None else ""
        )
        _polygon_controls = mo.Html(
            f"""
            <div class="tm-card-mid">
              <div class="tm-panel-grid">
                <div class="tm-panel">
                  <h3 class="tm-panel-title">Outer Shape</h3>
                  {_outer_sliders}
                </div>
                <div class="tm-panel">
                  <h3 class="tm-panel-title">Shape to Fit Inside</h3>
                  {inner_w.text}
                  {inner_h.text}
                </div>
              </div>
            </div>
            """
        )
    else:
        outer_w = None
        outer_h = None
        inner_w = None
        inner_h = None
        _polygon_controls = None
    _polygon_controls
    return inner_h, inner_w, outer_h, outer_w


@app.cell
def _(
    adapters,
    html,
    inner_h,
    inner_w,
    mo,
    outer_h,
    outer_w,
    registry,
    selected_slug,
    shape_radio,
):
    if (
        selected_slug == "polygon_area"
        and shape_radio is not None
        and outer_w is not None
        and inner_w is not None
        and inner_h is not None
    ):
        _h_val = outer_h.value if outer_h is not None else outer_w.value
        _result = adapters.run_polygon_demo(
            shape_radio.value,
            outer_w.value,
            _h_val,
            inner_w.value,
            inner_h.value,
        )
        _spec_md = registry.load_solution_markdown("polygon_area")
        _accordion = mo.accordion({"Project Specification": mo.md(_spec_md)})
        _label = html.escape(str(_result["label"]))
        _picture = html.escape(str(_result["picture"]).rstrip())

        _polygon_view = mo.Html(
            f"""
            <div class="tm-card-bottom">
              <div class="tm-instance-row">
                <span class="tm-instance-label">Active instance</span>
                <code class="tm-instance-code">{_label}</code>
              </div>
              <div class="tm-metrics-grid">
                <div class="tm-metric-card">
                  <span class="tm-metric-label">Area</span>
                  <span class="tm-metric-value">{_result['area']}</span>
                </div>
                <div class="tm-metric-card">
                  <span class="tm-metric-label">Perimeter</span>
                  <span class="tm-metric-value">{_result['perimeter']}</span>
                </div>
                <div class="tm-metric-card">
                  <span class="tm-metric-label">Diagonal</span>
                  <span class="tm-metric-value tm-metric-value--cyan">{_result['diagonal']:.2f}</span>
                </div>
                <div class="tm-metric-card">
                  <span class="tm-metric-label">Times Inner Fits</span>
                  <span class="tm-metric-value tm-metric-value--magenta">{_result['amount_inside']}</span>
                </div>
              </div>
              <div class="tm-preview-grid">
                <div class="tm-subblock">
                  <span class="tm-subblock-label">Visual Preview</span>
                  {_result['svg']}
                </div>
                <div class="tm-subblock">
                  <span class="tm-subblock-label">ASCII Output (get_picture())</span>
                  <pre class="tm-terminal">{_picture}</pre>
                </div>
              </div>
              {_accordion.text}
            </div>
            """
        )
    else:
        _polygon_view = None
    _polygon_view
    return


@app.cell
def _(mo):
    # State for User Configuration Manager demo: (settings_dict, status_message)
    get_cfg_state, set_cfg_state = mo.state(
        (
            {
                "theme": "light",
                "language": "english",
                "notifications": "enabled",
            },
            "Ready — add, update, or remove a setting below.",
        )
    )
    return get_cfg_state, set_cfg_state


@app.cell
def _(mo, selected_slug):
    if selected_slug == "user_configuration_manager":
        cfg_key_input = mo.ui.text(
            label="Setting name",
            placeholder="e.g. theme or volume",
        )
        cfg_val_input = mo.ui.text(
            label="Setting value",
            placeholder="e.g. dark or high",
        )
        _cfg_inputs = mo.Html(
            f"""
            <div class="tm-card-mid">
              <div class="tm-panel">
                <h3 class="tm-panel-title">Setting Parameters</h3>
                <div class="tm-panel-grid">
                  <div>{cfg_key_input.text}</div>
                  <div>{cfg_val_input.text}</div>
                </div>
              </div>
            </div>
            """
        )
    else:
        cfg_key_input = None
        cfg_val_input = None
        _cfg_inputs = None
    _cfg_inputs
    return cfg_key_input, cfg_val_input


@app.cell
def _(adapters, cfg_key_input, cfg_val_input, mo, selected_slug, set_cfg_state):
    if (
        selected_slug == "user_configuration_manager"
        and cfg_key_input is not None
        and cfg_val_input is not None
    ):

        def _make_handler(action: str):
            def _on_click(_event):
                def _update(prev):
                    prev_settings, _ = prev
                    next_settings, msg, _ = adapters.apply_config_action(
                        prev_settings,
                        action,
                        cfg_key_input.value,
                        cfg_val_input.value,
                    )
                    return (next_settings, msg)

                set_cfg_state(_update)

            return _on_click

        _btn_row = mo.hstack(
            [
                mo.ui.button(
                    label="Add setting",
                    kind="success",
                    on_click=_make_handler("add"),
                ),
                mo.ui.button(
                    label="Update setting",
                    kind="neutral",
                    on_click=_make_handler("update"),
                ),
                mo.ui.button(
                    label="Delete setting",
                    kind="danger",
                    on_click=_make_handler("delete"),
                ),
                mo.ui.button(
                    label="Reset defaults",
                    kind="warn",
                    on_click=_make_handler("reset"),
                ),
            ],
            gap=0.75,
        )
        _cfg_buttons = mo.Html(
            f'<div class="tm-card-mid">{_btn_row.text}</div>'
        )
    else:
        _cfg_buttons = None
    _cfg_buttons
    return


@app.cell
def _(get_cfg_state, html, mo, registry, selected_slug):
    if selected_slug == "user_configuration_manager":
        _settings, _status = get_cfg_state()
        _mod = registry.load_solution_module("user_configuration_manager")
        _formatted = html.escape(_mod.view_settings(_settings))
        _rows = [
            {"Setting": k.capitalize(), "Value": v}
            for k, v in _settings.items()
        ]
        _table_html = (
            mo.ui.table(_rows, selection=None).text
            if _rows
            else '<p class="tm-card-summary">No settings stored.</p>'
        )
        _spec_md = registry.load_solution_markdown(
            "user_configuration_manager"
        )
        _accordion = mo.accordion({"Project Specification": mo.md(_spec_md)})
        _status_safe = html.escape(_status)

        _cfg_view = mo.Html(
            f"""
            <div class="tm-card-bottom">
              <div class="tm-callout">{_status_safe}</div>
              <div class="tm-preview-grid">
                <div class="tm-subblock">
                  <span class="tm-subblock-label">Current Settings Table</span>
                  {_table_html}
                </div>
                <div class="tm-subblock">
                  <span class="tm-subblock-label">Program Output (view_settings())</span>
                  <pre class="tm-terminal">{_formatted}</pre>
                </div>
              </div>
              {_accordion.text}
            </div>
            """
        )
    else:
        _cfg_view = None
    _cfg_view
    return


@app.cell
def _(mo, registry, selected_entry):
    if selected_entry.status != "ready":
        _spec_md = registry.load_solution_markdown(selected_entry.slug)
        _accordion = mo.accordion({"Project Specification": mo.md(_spec_md)})
        _wip_view = mo.Html(
            f"""
            <div class="tm-card-bottom">
              <div class="tm-callout-warn">
                <div>
                  <strong>Work in progress</strong> — this solution's interactive
                  demo is queued. You can still inspect the project specification below.
                </div>
              </div>
              {_accordion.text}
            </div>
            """
        )
    else:
        _wip_view = None
    _wip_view
    return


if __name__ == "__main__":
    app.run()
