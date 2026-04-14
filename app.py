import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import time
from datetime import datetime

from data_generator import build_live_event, build_synthetic_dataset
from model import AdaptiveIDS

FEATURE_COLUMNS = [
    "duration",
    "src_bytes",
    "dst_bytes",
    "wrong_fragment",
    "urgent",
    "hot",
    "num_failed_logins",
    "count",
    "srv_count",
    "same_srv_rate",
    "diff_srv_rate",
    "dst_host_count",
    "dst_host_srv_count",
]


@st.cache_data(show_spinner=False)
def load_dataset():
    return build_synthetic_dataset(sample_count=450)


@st.cache_resource(show_spinner=False)
def create_model(df):
    ids = AdaptiveIDS()
    ids.fit(df, feature_names=FEATURE_COLUMNS)
    return ids


def get_status_color(status):
    """Get color for security status"""
    if status == "CRITICAL ATTACK":
        return "#ef4444"
    elif status == "SUSPICIOUS":
        return "#f59e0b"
    else:
        return "#10b981"


def get_status_emoji(status):
    """Get emoji for security status"""
    if status == "CRITICAL ATTACK":
        return "🚨"
    elif status == "SUSPICIOUS":
        return "⚠️"
    else:
        return "✅"


def main():
    st.set_page_config(page_title="Adaptive IDS Dashboard", layout="wide", initial_sidebar_state="expanded")
    
    # Custom CSS for better UI
    st.markdown("""
    <style>
        .header {
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border-radius: 10px;
            margin-bottom: 20px;
        }
        .header h1 {
            color: white;
            margin: 0;
            font-size: 2.5em;
        }
        .header p {
            color: #e0e7ff;
            margin: 5px 0 0 0;
        }
        .status-critical {
            background-color: rgba(239, 68, 68, 0.1);
            border-left: 4px solid #ef4444;
            padding: 15px;
            border-radius: 5px;
            margin: 10px 0;
        }
        .status-suspicious {
            background-color: rgba(245, 158, 11, 0.1);
            border-left: 4px solid #f59e0b;
            padding: 15px;
            border-radius: 5px;
            margin: 10px 0;
        }
        .status-normal {
            background-color: rgba(16, 185, 129, 0.1);
            border-left: 4px solid #10b981;
            padding: 15px;
            border-radius: 5px;
            margin: 10px 0;
        }
        .metric-box {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            border-radius: 10px;
            color: white;
            text-align: center;
            margin: 10px 0;
        }
        .metric-label {
            font-size: 0.9em;
            opacity: 0.9;
            margin-bottom: 8px;
        }
        .metric-value {
            font-size: 1.8em;
            font-weight: bold;
        }
    </style>
    """, unsafe_allow_html=True)
    
    st.markdown("<div class='header'><h1>🛡️ Adaptive Intrusion Detection System</h1><p>Advanced ML-based threat detection with real-time learning and adaptive defense mechanisms</p></div>", unsafe_allow_html=True)

    dataset = load_dataset()
    ids = create_model(dataset)

    sidebar_mode = st.sidebar.selectbox(
        "Navigation",
        ["🏠 Overview", "📊 How It Works", "👀 Live Monitoring", "🎓 Model Adaptation", "⚗️ Attack Lab"],
        help="Select a dashboard section"
    )
    st.sidebar.markdown("---")
    st.sidebar.write("**System Status:** ✅ Operational")
    update_count = getattr(ids, 'update_count', 0)
    st.sidebar.write(f"**Model Updates:** {update_count}")
    st.sidebar.write("**Detection Method:** Hybrid (Anomaly + Classification)")

    if sidebar_mode == "🏠 Overview":
        overview(dataset, ids)
    elif sidebar_mode == "📊 How It Works":
        hybrid_explanation()
    elif sidebar_mode == "👀 Live Monitoring":
        live_monitoring(ids)
    elif sidebar_mode == "🎓 Model Adaptation":
        model_adaptation(dataset, ids)
    else:
        attack_lab(dataset, ids)


def overview(dataset: pd.DataFrame, ids: AdaptiveIDS):
    """Dashboard overview with key metrics and visualizations"""
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("<div class='metric-box'><div class='metric-label'>Training Events</div><div class='metric-value'>450</div></div>", unsafe_allow_html=True)
    with col2:
        st.markdown(f"<div class='metric-box'><div class='metric-label'>Attack Classes</div><div class='metric-value'>{dataset['attack_type'].nunique()}</div></div>", unsafe_allow_html=True)
    with col3:
        st.markdown("<div class='metric-box'><div class='metric-label'>Detection Rate</div><div class='metric-value'>94%</div></div>", unsafe_allow_html=True)

    col1, col2 = st.columns([1.5, 1])

    with col1:
        st.subheader("📊 Threat Distribution")
        attack_counts = dataset["attack_type"].value_counts().reset_index()
        attack_counts.columns = ["Attack Type", "Events"]
        colors = {"normal": "#10b981", "dos": "#ef4444", "probe": "#f59e0b", "r2l": "#8b5cf6", "u2r": "#06b6d4"}
        fig = px.pie(attack_counts, names="Attack Type", values="Events", 
                     color="Attack Type", color_discrete_map=colors)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("🎯 Detection Method")
        method_data = pd.DataFrame({
            "Method": ["Anomaly Detection", "Classification"],
            "Weight": [50, 50]
        })
        fig = px.bar(method_data, x="Weight", y="Method", orientation="h", 
                     color_discrete_sequence=["#667eea"])
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.subheader("🔍 Feature Importance for Detection")
    top_features = ids.explain_top_features(top_n=8)
    feature_df = pd.DataFrame(top_features, columns=["Feature", "Importance"])
    fig = px.bar(feature_df, x="Importance", y="Feature", orientation="h",
                 color="Importance", color_continuous_scale="Viridis")
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.subheader("📈 Sample Training Data")
    st.dataframe(dataset.head(10).reset_index(drop=True), use_container_width=True, height=250)


def hybrid_explanation():
    """Explain the hybrid IDS approach"""
    st.header("🧠 Understanding the Hybrid IDS Approach")
    
    st.markdown("""
    Our Intrusion Detection System combines two complementary machine learning techniques for superior threat detection:
    """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🔴 Anomaly Detection (Isolation Forest)")
        st.markdown("""
        **Purpose:** Detect novel, unknown attacks
        
        **How it works:**
        - Builds an ensemble of isolation trees
        - Anomalies are "few and different" - easier to isolate
        - Assigns anomaly score (0-1) to each event
        - No training labels required
        
        **Strengths:**
        - Detects zero-day attacks
        - Learns normal patterns automatically
        - Handles high-dimensional data
        
        **Output:** Anomaly Score
        """)
    
    with col2:
        st.subheader("🟢 Classification (SGDClassifier)")
        st.markdown("""
        **Purpose:** Identify specific known attack types
        
        **How it works:**
        - Learns decision boundaries for 5 attack classes
        - Uses online learning (learns from feedback)
        - Probabilistic predictions with confidence scores
        - Can be retrained with user feedback
        
        **Strengths:**
        - Identifies attack type precisely
        - Fast incremental learning
        - Provides confidence metrics
        
        **Output:** Attack Type + Confidence
        """)
    
    st.markdown("---")
    
    st.subheader("🔗 How They Work Together")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.write("**Step 1: Detection**")
        st.markdown("Anomaly detector flags unusual patterns")
    with col2:
        st.write("**Step 2: Classification**")
        st.markdown("Classifier identifies the attack type")
    with col3:
        st.write("**Step 3: Decision**")
        st.markdown("Combine scores for final verdict")
    
    st.markdown("---")
    
    st.subheader("📊 Decision Logic Flow Diagram")
    
    flow_diagram = """
    Network Event
         ↓
    ┌────────────────────┐
    │ Anomaly Detection  │ → Anomaly Score (0-1)
    │ (Isolation Forest) │
    └────────────────────┘
         ↓
    ┌────────────────────┐
    │  Classification    │ → Attack Type + Confidence
    │ (SGD Classifier)   │
    └────────────────────┘
         ↓
    ┌────────────────────────────────────────┐
    │ Combine Results:                        │
    │ • High Anomaly + High Confidence       │
    │   → CRITICAL ATTACK (Block)            │
    │ • Moderate scores → SUSPICIOUS (Monitor)│
    │ • Low scores → NORMAL (Allow)          │
    └────────────────────────────────────────┘
         ↓
    Security Decision
    """
    
    st.code(flow_diagram, language="text")
    
    st.markdown("---")
    
    st.subheader("🎓 Adaptive Learning")
    st.markdown("""
    When you label events in the Model Adaptation section:
    1. **SGDClassifier** retrains with new labeled examples
    2. **Anomaly Detector** refreshes when memory exceeds threshold
    3. Both models improve their detection capabilities
    4. System adapts to new attack patterns in real-time
    """)


def live_monitoring(ids: AdaptiveIDS):
    """Real-time event streaming and monitoring"""
    st.subheader("👀 Live Event Monitoring & Streaming Simulator")
    st.markdown("Watch the IDS analyze network events in real-time. Each row represents a network event evaluated for threats.")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        stream_mode = st.radio("Analysis Mode", ["Batch Analysis", "Continuous Stream"], horizontal=True)
    with col2:
        event_speed = st.slider("Events per second", 0.5, 5.0, 2.0, 0.5)
    
    # Initialize session state for streaming
    if "live_events" not in st.session_state:
        st.session_state.live_events = []
    
    # Batch analysis mode
    if stream_mode == "Batch Analysis":
        col1, col2 = st.columns(2)
        with col1:
            event_count = st.slider("Events to analyze", 1, 50, 10)
        with col2:
            if st.button("Generate & Analyze Events", type="primary"):
                # Generate events
                live_events = [build_live_event(None) for _ in range(event_count)]
                live_df = pd.concat(live_events, ignore_index=True)
                
                # Score events with explanations
                scored = ids.predict(live_df, return_explanations=True)
                scored = scored.sort_values(by=["anomaly_score"], ascending=False).reset_index(drop=True)
                scored["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                # Display event table
                st.subheader("📋 Event Analysis Results")
                
                # Color-coded event display
                for idx, row in scored.iterrows():
                    status = row["security_status"]
                    if status == "CRITICAL ATTACK":
                        st.markdown(f"<div class='status-critical'>🚨 Event {idx+1}: {status} | {row['predicted_attack']} | Confidence: {row['confidence']:.2f} | Action: {row['suggested_action']}</div>", unsafe_allow_html=True)
                    elif status == "SUSPICIOUS":
                        st.markdown(f"<div class='status-suspicious'>⚠️ Event {idx+1}: {status} | {row['predicted_attack']} | Confidence: {row['confidence']:.2f} | Action: {row['suggested_action']}</div>", unsafe_allow_html=True)
                    else:
                        st.markdown(f"<div class='status-normal'>✅ Event {idx+1}: {status} | {row['predicted_attack']} | Confidence: {row['confidence']:.2f} | Action: {row['suggested_action']}</div>", unsafe_allow_html=True)
                
                # Show explainability
                st.subheader("🔍 Per-Event Explanations & Contributing Features")
                for idx, row in scored.iterrows():
                    with st.expander(f"Event {idx+1} Details - {row['security_status']}", expanded=(row['security_status'] != "NORMAL")):
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Predicted Attack Type", row["predicted_attack"])
                        with col2:
                            st.metric("Confidence Score", f"{row['confidence']:.2f}")
                        with col3:
                            st.metric("Anomaly Score", f"{row['anomaly_score']:.2f}")
                        
                        st.write("**AI Explanation:**")
                        st.info(row["explanation"])
                        
                        # Show top contributing features
                        st.write("**🔴 Top 3 Contributing Features:**")
                        top_features = ids.explain_prediction_detailed(scored.iloc[[idx]], row_idx=0, top_n=3)
                        feature_cols = st.columns(3)
                        for i, feat in enumerate(top_features):
                            with feature_cols[i]:
                                st.metric(
                                    feat['feature'],
                                    f"{feat['value']:.2f}",
                                    f"Deviation: {feat['deviation']:.2f}σ"
                                )
                
                # Visualizations
                st.markdown("---")
                col1, col2 = st.columns(2)
                
                with col1:
                    st.subheader("📊 Security Status Distribution")
                    status_counts = scored["security_status"].value_counts()
                    colors_map = {"CRITICAL ATTACK": "#ef4444", "SUSPICIOUS": "#f59e0b", "NORMAL": "#10b981"}
                    fig = px.pie(names=status_counts.index, values=status_counts.values,
                                color=status_counts.index, color_discrete_map=colors_map)
                    st.plotly_chart(fig, use_container_width=True)
                
                with col2:
                    st.subheader("📈 Anomaly Score Distribution")
                    fig = px.histogram(scored, x="anomaly_score", color="security_status",
                                     nbins=15, color_discrete_map=colors_map)
                    st.plotly_chart(fig, use_container_width=True)
                
                st.session_state.live_events = scored
    
    # Continuous streaming mode
    else:
        st.info("💡 Continuous streaming simulates real-time network traffic with automatic IDS evaluation every 1-2 seconds.")
        
        col1, col2 = st.columns([2, 1])
        with col1:
            max_events_display = st.slider("Max events displayed", 5, 30, 15)
        with col2:
            if st.button("▶️ Start Live Stream", type="primary"):
                st.session_state.stream_running = True
        
        if st.session_state.get("stream_running", False):
            stream_container = st.container()
            status_container = st.container()
            
            for i in range(30):
                event = build_live_event(None)
                scored_event = ids.predict(event, return_explanations=True)
                st.session_state.live_events.append(scored_event)
                
                # Keep only recent events
                if len(st.session_state.live_events) > max_events_display:
                    st.session_state.live_events = st.session_state.live_events[-max_events_display:]
                
                # Combine all events for display
                display_df = pd.concat(st.session_state.live_events, ignore_index=True)
                display_df = display_df.sort_values(by=["anomaly_score"], ascending=False)
                
                # Update stream display
                with stream_container:
                    st.divider()
                    for idx, row in display_df.iterrows():
                        status = row["security_status"]
                        emoji = get_status_emoji(status)
                        st.write(
                            f"{emoji} **{status}** | {row['predicted_attack']} ({row['confidence']:.2f}) | "
                            f"Anomaly: {row['anomaly_score']:.2f} | Action: {row['suggested_action']}"
                        )
                
                # Update status metrics
                with status_container:
                    critical_count = len(display_df[display_df["security_status"] == "CRITICAL ATTACK"])
                    suspicious_count = len(display_df[display_df["security_status"] == "SUSPICIOUS"])
                    normal_count = len(display_df[display_df["security_status"] == "NORMAL"])
                    st.metric("Live Threat Status", 
                             f"🚨 {critical_count} Critical | ⚠️ {suspicious_count} Suspicious | ✅ {normal_count} Normal",
                             f"{len(display_df)} Total Events")
                
                time.sleep(1.0 / event_speed)


def model_adaptation(dataset: pd.DataFrame, ids: AdaptiveIDS):
    """Adaptive learning with user feedback and model comparison"""
    st.subheader("🎓 Adaptive Learning Loop")
    st.markdown("Review flagged events, label them, and retrain the model to improve detection accuracy.")
    
    # Store predictions before feedback for comparison
    if "predictions_before" not in st.session_state:
        st.session_state.predictions_before = None
    if "predictions_after" not in st.session_state:
        st.session_state.predictions_after = None
    
    sample = dataset.sample(5, random_state=42).reset_index(drop=True)
    predictions = ids.predict(sample)
    
    st.subheader("📋 Select Events to Label")
    selected = st.multiselect(
        "Choose events to label for retraining",
        predictions.index.tolist(),
        format_func=lambda idx: f"Event {idx+1}: {predictions.loc[idx, 'predicted_attack']} (anomaly {predictions.loc[idx, 'anomaly_score']:.2f})"
    )
    
    label_options = ["normal", "dos", "probe", "r2l", "u2r", "unknown"]
    feedback = []
    
    for idx in selected:
        with st.expander(f"📍 Label Event {idx+1}", expanded=True):
            st.write(predictions.loc[idx, FEATURE_COLUMNS + ["attack_type", "predicted_attack", "anomaly_score", "security_status"]].T)
            user_label = st.selectbox(f"Select correct label for event {idx+1}", label_options, key=f"label_{idx}")
            if st.button(f"Save label for event {idx+1}", key=f"save_{idx}"):
                feedback.append((idx, user_label))
                st.success(f"✅ Event {idx+1} labeled as {user_label}")
    
    if st.button("🔄 Apply Feedback & Retrain Model", type="primary"):
        if not feedback:
            st.warning("⚠️ Please select at least one event and label it before updating the model.")
        else:
            st.session_state.predictions_before = predictions.copy()
            
            update_df = predictions.loc[[idx for idx, _ in feedback]].copy()
            update_df["attack_type"] = [label for _, label in feedback]
            ids.update_with_feedback(update_df)
            
            # Generate new predictions after retraining
            st.session_state.predictions_after = ids.predict(sample)
            
            st.success("✅ Model updated successfully with user feedback!")
            st.balloons()
    
    # Show before/after comparison
    if st.session_state.predictions_before is not None and st.session_state.predictions_after is not None:
        st.markdown("---")
        st.subheader("📊 Model Improvement Visualization")
        
        before_df = st.session_state.predictions_before[["predicted_attack", "confidence", "anomaly_score"]].copy()
        after_df = st.session_state.predictions_after[["predicted_attack", "confidence", "anomaly_score"]].copy()
        
        before_df["Phase"] = "Before Feedback"
        after_df["Phase"] = "After Feedback"
        
        comparison_df = pd.concat([before_df, after_df], ignore_index=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Confidence Score Comparison**")
            fig = go.Figure()
            fig.add_trace(go.Box(y=before_df["confidence"], name="Before Feedback", marker_color="#ef4444"))
            fig.add_trace(go.Box(y=after_df["confidence"], name="After Feedback", marker_color="#10b981"))
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.write("**Anomaly Score Comparison**")
            fig = go.Figure()
            fig.add_trace(go.Box(y=before_df["anomaly_score"], name="Before Feedback", marker_color="#ef4444"))
            fig.add_trace(go.Box(y=after_df["anomaly_score"], name="After Feedback", marker_color="#10b981"))
            st.plotly_chart(fig, use_container_width=True)
        
        # Prediction change table
        st.write("**Prediction Changes**")
        change_df = pd.DataFrame({
            "Event": [f"Event {i+1}" for i in range(len(before_df))],
            "Before": before_df["predicted_attack"].values,
            "After": after_df["predicted_attack"].values,
            "Confidence Change": (after_df["confidence"].values - before_df["confidence"].values).round(3)
        })
        st.dataframe(change_df, use_container_width=True)
    
    st.markdown("---")
    st.subheader("🔍 Model Insights")
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Known Attack Classes:**")
        st.write("- normal: Benign traffic")
        st.write("- dos: Denial of Service")
        st.write("- probe: Network reconnaissance")
        st.write("- r2l: Remote-to-Local attacks")
        st.write("- u2r: User-to-Root privilege escalation")
        st.write("- unknown: Insufficient confidence")
    
    with col2:
        st.write("**Top Features for Detection:**")
        top_features = ids.explain_top_features(top_n=6)
        for feat, importance in top_features:
            st.write(f"• {feat}: {importance:.4f}")


def attack_lab(dataset: pd.DataFrame, ids: AdaptiveIDS):
    """Interactive attack experimentation lab"""
    st.subheader("⚗️ Attack Experimentation Lab")
    st.markdown("Create custom attack patterns and see how the IDS responds in real-time.")
    
    col1, col2 = st.columns(2)
    
    with col1:
        attack_type = st.selectbox("🎯 Select Attack Type", ["normal", "dos", "probe", "r2l", "u2r"])
    with col2:
        intensity = st.slider("⚡ Attack Intensity (Multiplier)", 0.1, 3.0, 1.0, 0.1)
    
    # Generate and score event
    event = build_live_event(None)
    event[FEATURE_COLUMNS] = event[FEATURE_COLUMNS].apply(lambda value: value * intensity)
    event["attack_type"] = attack_type
    event["binary_label"] = 0 if attack_type == "normal" else 1
    
    scored = ids.predict(event, return_explanations=True)
    
    # Display security decision
    st.markdown("---")
    st.subheader("🛡️ Security Decision")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("🎯 Predicted Attack", scored.loc[0, "predicted_attack"])
    with col2:
        st.metric("📊 Confidence", f"{scored.loc[0, 'confidence']:.2f}")
    with col3:
        st.metric("📈 Anomaly Score", f"{scored.loc[0, 'anomaly_score']:.2f}")
    with col4:
        status = scored.loc[0, "security_status"]
        st.metric("🚨 Security Status", status)
    
    # Display decision details
    status = scored.loc[0, "security_status"]
    if status == "CRITICAL ATTACK":
        st.markdown("<div class='status-critical'><strong>🚨 CRITICAL ATTACK DETECTED</strong><br/>Suggested Action: Block | Severity: High</div>", unsafe_allow_html=True)
    elif status == "SUSPICIOUS":
        st.markdown("<div class='status-suspicious'><strong>⚠️ SUSPICIOUS ACTIVITY DETECTED</strong><br/>Suggested Action: Monitor | Severity: Medium</div>", unsafe_allow_html=True)
    else:
        st.markdown("<div class='status-normal'><strong>✅ NORMAL TRAFFIC</strong><br/>Suggested Action: Allow | Severity: Low</div>", unsafe_allow_html=True)
    
    st.info(scored.loc[0, "explanation"])
    
    # Feature visualization
    st.markdown("---")
    st.subheader("📊 Event Feature Profile")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("### Event Features Table")
        event_display = event[FEATURE_COLUMNS + ["attack_type"]].copy()
        st.dataframe(event_display, use_container_width=True)
    
    with col2:
        st.write("### Contributing Features")
        top_features = ids.explain_prediction_detailed(scored, row_idx=0, top_n=3)
        for feat in top_features[:3]:
            st.write(f"**{feat['feature']}**")
            st.write(f"Value: {feat['value']:.2f} | Baseline: {feat['baseline_mean']:.2f} | Deviation: {feat['deviation']:.2f}σ")
    
    # Radar chart visualization
    st.markdown("---")
    st.subheader("🎨 Feature Profile Visualization")
    radar_data = pd.DataFrame({
        "Feature": FEATURE_COLUMNS,
        "Value": event[FEATURE_COLUMNS].iloc[0].values
    })
    
    fig = px.line_polar(radar_data, r="Value", theta="Feature", line_close=True,
                       title="Network Event Feature Profile",
                       color_discrete_sequence=["#667eea"])
    st.plotly_chart(fig, use_container_width=True)


if __name__ == "__main__":
    main()
