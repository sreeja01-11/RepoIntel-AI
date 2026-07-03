import streamlit as st
import requests
import plotly.express as px
import pandas as pd

st.set_page_config(page_title="AI Repo Intel", layout="wide")

st.title("AI-Powered GitHub Repository Intelligence")

with st.sidebar:
    st.header("Settings")
    repo_url = st.text_input("GitHub Repository URL", placeholder="https://github.com/owner/repo")
    force_clone = st.checkbox("Force Re-clone")
    analyze_btn = st.button("Run Intelligence Pipeline", type="primary")

if analyze_btn and repo_url:
    with st.spinner("Analyzing repository..."):
        try:
            response = requests.post(
                "http://127.0.0.1:8000/analyze", 
                json={"github_url": repo_url, "force": force_clone},
                timeout=60 
            )
            if response.status_code == 200:
                data = response.json()
                metrics = data.get("metrics", {})
                overall = metrics.get("overall_stats", {})
                st.subheader(f"Results for: {data.get('repo_name', 'Unknown')}")
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Total Files", overall.get("total_files", 0))
                c2.metric("LOC", f"{overall.get('total_lines_of_code', 0):,}")
                c3.metric("Functions", overall.get("total_functions", 0))
                c4.metric("Maintainability", f"{metrics.get('repo_maintainability_avg', 0)}/100")
                st.divider()
                l, r = st.columns(2)
                with l:
                    st.write("### Complexity Hotspots")
                    hotspots = metrics.get("complexity_hotspots", [])
                    if hotspots:
                        df = pd.DataFrame(hotspots)
                        fig = px.bar(df, x="avg_complexity", y="file", orientation='h', color="avg_complexity")
                        st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.write("No complexity data available.")
                with r:
                    st.write("### Top Dependencies")
                    deps = overall.get("top_dependencies", {})
                    if deps:
                        df_deps = pd.DataFrame(list(deps.items()), columns=["Lib", "Count"])
                        st.plotly_chart(px.pie(df_deps, values="Count", names="Lib"), use_container_width=True)
                st.divider()
                st.write("### AI Architecture Summary")
                st.markdown(data.get("ai_summary", "AI Summary could not be generated."))
                st.divider()
                st.write("### Dependency Graph")
                graph = data.get("graph_data", {})
                links = graph.get("links") or graph.get("edges") or []
                nodes = graph.get("nodes") or []
                st.success(f"Graph analyzed: {len(nodes)} files and {len(links)} connections.")
            else:
                st.error(f"Backend Error: {response.text}")
        except Exception as e:
            st.error(f"Dashboard Error: {str(e)}")

elif analyze_btn and not repo_url:
    st.warning("Please enter a URL.")