with open("frontend/src/App.tsx", "r") as f:
    content = f.read()

# Make the View Historical function
view_historic_code = """
  const viewHistoricReport = async (id: number) => {
    try {
      const res = await fetch(`http://localhost:8000/api/reports/${id}`);
      if (!res.ok) throw new Error("Could not find record");
      const data = await res.json();
      setResult(data);
      setFile(new File([], data.filename)); // mock file object just for UI
      setActiveTab('scanner');
    } catch(err) {
      alert("Error loading historical report.");
    }
  };
"""

content = content.replace("  const fetchReports", view_historic_code + "\n  const fetchReports")

# Update table headers
content = content.replace("""                        <th className="p-6 text-right pr-8">Resolution</th>
                      </tr>""", """                        <th className="p-6 text-right pr-8">Resolution</th>
                        <th className="p-6 text-center">Action</th>
                      </tr>""")

# Update table rows
content = content.replace("""                          <td className="p-6 text-right pr-8">{getStatusBadge(r.status)}</td>
                        </tr>""", """                          <td className="p-6 text-right pr-8">{getStatusBadge(r.status)}</td>
                          <td className="p-6 text-center">
                            <button onClick={() => viewHistoricReport(r.id!)} className="text-blue-600 hover:text-blue-800 font-bold bg-blue-50 hover:bg-blue-100 px-3 py-1.5 rounded-lg text-sm transition-colors">
                              View
                            </button>
                          </td>
                        </tr>""")

# If viewing historic, "Run New" should clear the mock file properly
# Currently `retry` function accomplishes this!

with open("frontend/src/App.tsx", "w") as f:
    f.write(content)
