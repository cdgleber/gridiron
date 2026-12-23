from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

from jinja2 import Environment

from gridiron.scoring import BetterRow, PlayoffRow, PopularityRow, TeamRow

_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#0f172a">
<title>NFL Pool Standings</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
         background: #0f172a; color: #e2e8f0; padding: 24px; }
  .container { max-width: 1100px; margin: 0 auto; }
  h1 { font-size: 1.8rem; margin-bottom: 4px; }
  .updated { color: #94a3b8; font-size: 0.85rem; margin-bottom: 24px; }
  .card { background: #1e293b; border-radius: 12px; padding: 20px; margin-bottom: 24px; }
  h2 { font-size: 1.2rem; margin-bottom: 12px; }
  input.search { padding: 8px 14px; border-radius: 8px; border: 1px solid #334155;
                 background: #0f172a; color: #e2e8f0; margin-bottom: 12px; width: 100%;
                 max-width: 320px; font-size: 16px; }
  .table-wrap { overflow-x: auto; -webkit-overflow-scrolling: touch; }
  .table-wrap.scroll-y { max-height: 60vh; overflow-y: auto; }
  table { width: 100%; min-width: 480px; border-collapse: collapse; }
  th { text-align: left; padding: 10px; cursor: pointer; background: #334155;
       position: sticky; top: 0; white-space: nowrap; }
  th:first-child { border-top-left-radius: 8px; }
  th:last-child { border-top-right-radius: 8px; }
  td { padding: 10px; border-bottom: 1px solid #334155; }
  td:nth-child(2) { white-space: nowrap; }
  img.logo { max-width: 28px; height: auto; display: block; }
  .better-link { display: inline-block; color: #e2e8f0; cursor: pointer; background: #334155;
                 border: 1px solid #475569; border-radius: 999px; padding: 4px 10px;
                 font-size: 0.72rem; line-height: 1.5; margin: 2px 2px 2px 0; }
  .better-link:hover { background: #475569; border-color: #64748b; }
  .playoff-team { display: inline-flex; align-items: center; gap: 6px; background: #0f172a;
                  border: 1px solid #334155; border-radius: 999px; padding: 3px 10px 3px 4px;
                  font-size: 0.8rem; margin: 2px 4px 2px 0; white-space: nowrap; }
  .playoff-team img { width: 20px; height: 20px; }
  .clinch { color: #4ade80; font-weight: 700; font-size: 0.7rem; }
  .legend { color: #94a3b8; font-size: 0.8rem; margin: -6px 0 12px; }
  .muted { color: #64748b; }
  #playoffs td:nth-child(2) { text-align: center; }
  .active-filter { color: #0f172a; background: #f472b6; border-color: #f472b6; font-weight: 700; }

  @media (max-width: 600px) {
    body { padding: 12px; }
    .card { padding: 14px; margin-bottom: 16px; border-radius: 10px; }
    h1 { font-size: 1.4rem; }
    th, td { padding: 8px; font-size: 0.9rem; }
  }
</style>
</head>
<body>
<div class="container">
  <h1>NFL Pool Standings</h1>
  <div class="updated">Season {{ season }} &middot; Updated: {{ generated_at }}</div>

  <div class="card">
    <h2>Leaderboard</h2>
    <input class="search" id="searchBetters" placeholder="Search betters...">
    <div class="table-wrap">
    <table id="betters">
      <thead>
        <tr>
          <th scope="col" onclick="sortTable('betters', 0, false)">Better</th>
          <th scope="col" onclick="sortTable('betters', 1)">Score</th>
          <th scope="col" onclick="sortTable('betters', 2)">Wins</th>
          <th scope="col" onclick="sortTable('betters', 3)">Losses</th>
          <th scope="col" onclick="sortTable('betters', 4)">Ties</th>
          <th scope="col" onclick="sortTable('betters', 5)">Div Losses</th>
          <th scope="col" onclick="sortTable('betters', 6)">Games Played</th>
        </tr>
      </thead>
      <tbody>
        {% for row in better_rows %}
        <tr>
          <td>{{ row.name }}</td>
          <td>{{ row.score }}</td>
          <td>{{ row.wins }}</td>
          <td>{{ row.losses }}</td>
          <td>{{ row.ties }}</td>
          <td>{{ row.division_losses }}</td>
          <td>{{ row.games_played }}</td>
        </tr>
        {% endfor %}
      </tbody>
    </table>
    </div>
  </div>

  <div class="card">
    <h2>Playoff Teams</h2>
    <div class="legend">Picked teams that have clinched a playoff spot &middot; <span class="clinch">*</span> bye &middot; <span class="clinch">z</span> division &middot; <span class="clinch">y</span>/<span class="clinch">x</span> playoff berth</div>
    <div class="table-wrap">
    <table id="playoffs">
      <thead>
        <tr>
          <th scope="col" onclick="sortTable('playoffs', 0, false)">Better</th>
          <th scope="col" onclick="sortTable('playoffs', 1)">Clinched</th>
          <th scope="col">Teams</th>
        </tr>
      </thead>
      <tbody>
        {% for row in playoff_rows %}
        <tr>
          <td>{{ row.name }}</td>
          <td>{{ row.teams | length }}</td>
          <td>
            {% for team in row.teams %}<span class="playoff-team"><img src="{{ team.logo_url }}" alt="">{{ team.name }} <span class="clinch">{{ team.clincher }}</span></span>{% else %}<span class="muted">&mdash;</span>{% endfor %}
          </td>
        </tr>
        {% endfor %}
      </tbody>
    </table>
    </div>
  </div>

  <div class="card">
    <h2>Teams</h2>
    <input class="search" id="searchTeams" placeholder="Search teams...">
    <div class="table-wrap scroll-y">
    <table id="teams">
      <thead>
        <tr>
          <th scope="col"></th>
          <th scope="col" onclick="sortTable('teams', 1, false)">Team</th>
          <th scope="col" onclick="sortTable('teams', 2)">Score</th>
          <th scope="col" onclick="sortTable('teams', 3)">Wins</th>
          <th scope="col" onclick="sortTable('teams', 4)">Losses</th>
          <th scope="col" onclick="sortTable('teams', 5)">Ties</th>
          <th scope="col" onclick="sortTable('teams', 6)">Div Losses</th>
          <th scope="col" onclick="sortTable('teams', 7)">Games Played</th>
          <th scope="col">Betters</th>
        </tr>
      </thead>
      <tbody>
        {% for row in team_rows %}
        <tr>
          <td><img class="logo" src="{{ row.logo_url }}" alt=""></td>
          <td>{{ row.name }}</td>
          <td>{{ row.score }}</td>
          <td>{{ row.wins }}</td>
          <td>{{ row.losses }}</td>
          <td>{{ row.ties }}</td>
          <td>{{ row.division_losses }}</td>
          <td>{{ row.games_played }}</td>
          <td>
            {% for picker in row.pickers %}<span class="better-link" data-better="{{ picker }}">{{ picker }}</span>{% endfor %}
          </td>
        </tr>
        {% endfor %}
      </tbody>
    </table>
    </div>
  </div>

  <div class="card">
    <h2>Team Popularity</h2>
    <div class="table-wrap scroll-y">
    <table id="popularity">
      <thead>
        <tr>
          <th scope="col"></th>
          <th scope="col" onclick="sortTable('popularity', 1, false)">Team</th>
          <th scope="col" onclick="sortTable('popularity', 2)">Picks</th>
        </tr>
      </thead>
      <tbody>
        {% for row in popularity_rows %}
        <tr>
          <td><img class="logo" src="{{ row.logo_url }}" alt=""></td>
          <td>{{ row.name }}</td>
          <td>{{ row.pick_count }}</td>
        </tr>
        {% endfor %}
      </tbody>
    </table>
    </div>
  </div>
</div>

<script>
function sortTable(tableId, columnIndex, numeric = true) {
  const table = document.getElementById(tableId);
  const rows = Array.from(table.tBodies[0].rows);
  const current = table.dataset.sortCol === String(columnIndex) ? table.dataset.sortDir : "desc";
  const dir = current === "asc" ? "desc" : "asc";
  rows.sort((a, b) => {
    let x = a.cells[columnIndex].innerText.trim();
    let y = b.cells[columnIndex].innerText.trim();
    if (numeric) { x = parseFloat(x) || 0; y = parseFloat(y) || 0; }
    if (x < y) return dir === "asc" ? -1 : 1;
    if (x > y) return dir === "asc" ? 1 : -1;
    return 0;
  });
  rows.forEach(row => table.tBodies[0].appendChild(row));
  table.dataset.sortCol = String(columnIndex);
  table.dataset.sortDir = dir;
}

let activeBetterFilter = null;

function filterByBetter(name) {
  activeBetterFilter = activeBetterFilter === name ? null : name;
  const rows = document.getElementById("teams").tBodies[0].rows;
  for (const row of rows) {
    row.style.display = !activeBetterFilter || row.cells[8].innerText.includes(activeBetterFilter) ? "" : "none";
  }
  document.querySelectorAll(".better-link").forEach(el => {
    el.classList.toggle("active-filter", el.textContent === activeBetterFilter);
  });
}

document.getElementById("teams").addEventListener("click", (e) => {
  const el = e.target.closest(".better-link");
  if (el) filterByBetter(el.dataset.better);
});

function wireSearch(inputId, tableId, columnIndex) {
  document.getElementById(inputId).addEventListener("input", (e) => {
    const filter = e.target.value.toLowerCase();
    const rows = document.getElementById(tableId).tBodies[0].rows;
    for (const row of rows) {
      const text = row.cells[columnIndex].innerText.toLowerCase();
      row.style.display = text.includes(filter) ? "" : "none";
    }
  });
}

wireSearch("searchBetters", "betters", 0);
wireSearch("searchTeams", "teams", 1);
</script>
</body>
</html>
"""

_env = Environment(autoescape=True)
_template = _env.from_string(_TEMPLATE)


def render_page(
    better_rows: list[BetterRow],
    playoff_rows: list[PlayoffRow],
    team_rows: list[TeamRow],
    popularity_rows: list[PopularityRow],
    season: int,
    generated_at: datetime,
) -> str:
    return _template.render(
        better_rows=better_rows,
        playoff_rows=playoff_rows,
        team_rows=team_rows,
        popularity_rows=popularity_rows,
        season=season,
        generated_at=generated_at.astimezone(ZoneInfo("America/New_York")).strftime(
            "%Y-%m-%d %H:%M:%S %Z"
        ),
    )
