
%%writefile app.py

import streamlit as st
import pandas as pd
import plotly.express as px

# ------------------------------------------------
# 1. PAGE CONFIGURATION
# ------------------------------------------------

st.set_page_config(
    page_title="Hypertension Risk Analytics",
    page_icon="❤️",
    layout="wide"
)

# ------------------------------------------------
# 2. LOAD DATASET
# ------------------------------------------------

@st.cache_data
def load_data():
    url = "https://raw.githubusercontent.com/Agalya204/hypertension_Data/main/hypertension_clean.csv"
    return pd.read_csv(url)

df = load_data()

# ------------------------------------------------
# 3. APPLICATION TITLE
# ------------------------------------------------

st.title("Hypertension Risk Analytics")
st.write(
    "An interactive educational application for exploring "
    "hypertension patterns in a patient population."
)

st.info(
    "This application is for population-level exploration only. "
    "It is not a diagnostic or individual risk prediction tool."
)

# ------------------------------------------------
# 4. NAVIGATION
# ------------------------------------------------

page = st.sidebar.radio(
    "Select Section",
    ["Data Overview", "Interactive Visualization"]
)

# ------------------------------------------------
# 5. DATA OVERVIEW
# ------------------------------------------------

if page == "Data Overview":

    st.header("1. Data Overview")

    st.write(
        "This section provides an overview of the patient population, "
        "dataset quality and general hypertension patterns."
    )

    total_patients = len(df)
    total_features = len(df.columns)
    missing_values = df.isnull().sum().sum()
    duplicates = df.duplicated().sum()

    hypertension_percentage = (
        (df["Hypertension"] == "Yes").mean() * 100
    )

    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Patients", f"{total_patients:,}")
    col2.metric("Total Features", total_features)
    col3.metric("Hypertension (%)", f"{hypertension_percentage:.1f}%")
    col4.metric("Missing Values", missing_values)

    st.divider()

    # Population characteristics
    st.subheader("Patient Population Characteristics")

    col1, col2 = st.columns(2)

    with col1:
        st.write("**Age Summary**")
        st.write(f"Minimum Age: {df['Age'].min()}")
        st.write(f"Maximum Age: {df['Age'].max()}")
        st.write(f"Average Age: {df['Age'].mean():.1f} years")

    with col2:
        st.write("**Data Quality**")
        st.write(f"Missing Values: {missing_values}")
        st.write(f"Duplicate Records: {duplicates}")
        st.write(f"Dataset Rows: {total_patients}")

    st.divider()

    # Gender distribution
    st.subheader("Gender Distribution")

    gender_counts = df["Gender"].value_counts().reset_index()
    gender_counts.columns = ["Gender", "Patients"]

    fig = px.pie(
        gender_counts,
        names="Gender",
        values="Patients",
        title="Patient Distribution by Gender",
        hole=0.4
    )

    st.plotly_chart(fig, use_container_width=True)

    # Hypertension distribution
    st.subheader("Hypertension Classification")

    htn_counts = df["Hypertension"].value_counts().reset_index()
    htn_counts.columns = ["Classification", "Patients"]

    fig = px.bar(
        htn_counts,
        x="Classification",
        y="Patients",
        color="Classification",
        title="Hypertension vs No Hypertension",
        text_auto=True
    )

    st.plotly_chart(fig, use_container_width=True)

    # Blood pressure category
    st.subheader("Blood Pressure Category Distribution")

    bp_counts = df["BP_Category"].value_counts().reset_index()
    bp_counts.columns = ["BP Category", "Patients"]

    fig = px.bar(
        bp_counts,
        x="BP Category",
        y="Patients",
        title="Distribution of Blood Pressure Categories",
        text_auto=True
    )

    st.plotly_chart(fig, use_container_width=True)

    # Data quality explanation
    st.subheader("Data Preprocessing Information")

    st.write("""
    - Missing values were handled during data preprocessing.
    - Duplicate records were checked.
    - Gender categories were standardised.
    - Age groups and blood pressure categories were created
      to support further analysis.
    - Clinical measurements were retained for descriptive
      analysis rather than automatically removing outliers.
    """)

    st.caption(
        "Note: Blood pressure categories and hypertension classification "
        "may be related because blood pressure measurements can contribute "
        "to the classification."
    )

# ------------------------------------------------
# 6. INTERACTIVE VISUALIZATION
# ------------------------------------------------

elif page == "Interactive Visualization":

    st.header("2. Interactive Visualization")

    st.write(
        "Explore how demographic, lifestyle and clinical "
        "characteristics vary across hypertension groups."
    )

    # Sidebar filters
    st.sidebar.subheader("Patient Filters")

    age_options = sorted(df["Age_Group"].dropna().unique().tolist())
    gender_options = sorted(df["Gender"].dropna().unique().tolist())
    htn_options = sorted(df["Hypertension"].dropna().unique().tolist())

    selected_age = st.sidebar.multiselect(
        "Select Age Group",
        age_options,
        default=age_options
    )

    selected_gender = st.sidebar.multiselect(
        "Select Gender",
        gender_options,
        default=gender_options
    )

    selected_htn = st.sidebar.multiselect(
        "Hypertension Status",
        htn_options,
        default=htn_options
    )

    filtered_df = df[
        (df["Age_Group"].isin(selected_age)) &
        (df["Gender"].isin(selected_gender)) &
        (df["Hypertension"].isin(selected_htn))
    ]

    st.write(f"**Patients in selected population: {len(filtered_df):,}**")

    if filtered_df.empty:
        st.warning("No patients match the selected filters.")

    else:

        # Tabs within the visualization section
        tab1, tab2, tab3, tab4 = st.tabs([
            "Demographics",
            "Lifestyle",
            "Clinical Measurements",
            "Relationship Explorer"
        ])

        # --------------------------------------------
        # TAB 1: DEMOGRAPHICS
        # --------------------------------------------

        with tab1:

            st.subheader("Age and Gender Patterns")

            age_gender = (
                filtered_df.groupby(
                    ["Age_Group", "Gender"], observed=True
                )["Hypertension"]
                .apply(lambda x: (x == "Yes").mean() * 100)
                .reset_index(name="Hypertension Percentage")
            )

            fig = px.bar(
                age_gender,
                x="Age_Group",
                y="Hypertension Percentage",
                color="Gender",
                barmode="group",
                title="Hypertension Percentage by Age Group and Gender",
                labels={
                    "Age_Group": "Age Group",
                    "Hypertension Percentage": "Hypertension (%)"
                }
            )

            st.plotly_chart(fig, use_container_width=True)

            gender_comparison = (
                filtered_df.groupby("Gender")["Hypertension"]
                .apply(lambda x: (x == "Yes").mean() * 100)
                .reset_index(name="Hypertension Percentage")
            )

            fig = px.bar(
                gender_comparison,
                x="Gender",
                y="Hypertension Percentage",
                title="Hypertension Percentage by Gender",
                text_auto=".1f"
            )

            st.plotly_chart(fig, use_container_width=True)

        # --------------------------------------------
        # TAB 2: LIFESTYLE
        # --------------------------------------------

        with tab2:

            st.subheader("Lifestyle Factors")

            lifestyle_options = [
                "Physical_Activity",
                "Smoking_Status",
                "Stress_Level",
                "Alcohol_Consumption",
                "Family_History_HTN"
            ]

            selected_lifestyle = st.selectbox(
                "Choose a lifestyle factor",
                lifestyle_options
            )

            lifestyle_data = pd.crosstab(
                filtered_df[selected_lifestyle],
                filtered_df["Hypertension"],
                normalize="index"
            ) * 100

            lifestyle_data = lifestyle_data.reset_index()

            fig = px.bar(
                lifestyle_data,
                x=selected_lifestyle,
                y=["No", "Yes"],
                title=f"{selected_lifestyle.replace('_', ' ')} and Hypertension",
                barmode="stack",
                labels={
                    "value": "Percentage (%)",
                    "variable": "Hypertension Status"
                },
                color_discrete_map={
                    "No": "#3498DB",
                    "Yes": "#E74C3C"
                }
            )

            fig.update_layout(yaxis_range=[0, 100])

            st.plotly_chart(fig, use_container_width=True)

            st.subheader("Salt Intake and Sleep Duration")

            numeric_lifestyle = st.selectbox(
                "Choose a numerical lifestyle factor",
                ["Salt_Intake", "Sleep_Hours"]
            )

            fig = px.box(
                filtered_df,
                x="Hypertension",
                y=numeric_lifestyle,
                color="Hypertension",
                title=f"{numeric_lifestyle.replace('_', ' ')} by Hypertension Status"
            )

            st.plotly_chart(fig, use_container_width=True)

        # --------------------------------------------
        # TAB 3: CLINICAL MEASUREMENTS
        # --------------------------------------------

        with tab3:

            st.subheader("Clinical Measurements")

            clinical_options = [
                "BMI",
                "Waist_Circumference_cm",
                "Fasting_Glucose_mg_dL",
                "Cholesterol_mg_dL",
                "Creatinine_mg_dL",
                "Systolic_BP_mmHg",
                "Diastolic_BP_mmHg"
            ]

            selected_clinical = st.selectbox(
                "Select a clinical measurement",
                clinical_options
            )

            fig = px.box(
                filtered_df,
                x="Hypertension",
                y=selected_clinical,
                color="Hypertension",
                title=f"{selected_clinical.replace('_', ' ')} by Hypertension Status"
            )

            st.plotly_chart(fig, use_container_width=True)

            st.write("**Summary Statistics**")

            summary = filtered_df.groupby("Hypertension")[
                selected_clinical
            ].agg(["mean", "median", "std"]).round(2)

            st.dataframe(summary)

            st.caption(
                "Blood pressure measurements are shown descriptively. "
                "They may be part of the hypertension classification "
                "and should not be interpreted as independent predictors."
            )

        # --------------------------------------------
        # TAB 4: RELATIONSHIP EXPLORER
        # --------------------------------------------

        with tab4:

            st.subheader("Explore Relationships Between Variables")

            numerical_options = [
                "Age",
                "BMI",
                "Waist_Circumference_cm",
                "Salt_Intake",
                "Sleep_Hours",
                "Creatinine_mg_dL",
                "Fasting_Glucose_mg_dL",
                "Cholesterol_mg_dL",
                "Systolic_BP_mmHg",
                "Diastolic_BP_mmHg"
            ]

            col1, col2 = st.columns(2)

            with col1:
                x_variable = st.selectbox(
                    "Select X-axis",
                    numerical_options,
                    index=0
                )

            with col2:
                y_variable = st.selectbox(
                    "Select Y-axis",
                    numerical_options,
                    index=1
                )

            if x_variable == y_variable:
                st.warning("Please select two different variables.")

            else:
                fig = px.scatter(
                    filtered_df,
                    x=x_variable,
                    y=y_variable,
                    color="Hypertension",
                    color_discrete_map={
                        "No": "blue",
                        "Yes": "red"
                    },
                    opacity=0.5,
                    title=f"{x_variable} vs {y_variable}"
                )

                st.plotly_chart(fig, use_container_width=True)

                correlation = filtered_df[
                    [x_variable, y_variable]
                ].corr().iloc[0, 1]

                st.metric(
                    "Pearson Correlation",
                    f"{correlation:.2f}"
                )

                st.caption(
                    "Correlation describes a linear relationship between "
                    "two numerical variables. It does not establish causation."
                )

# ------------------------------------------------
# 7. FOOTER
# ------------------------------------------------

st.divider()

st.caption(
    "Hypertension Risk Analytics | Educational and population-level "
    "decision-support application | Not for individual diagnosis."
)
