
from dataclasses import dataclass, field
from io import BytesIO
from drafter import *
import pandas as pd


@dataclass
class Calculation:
    """Stores information about one completed statistical calculation."""

    column_name: str
    calculation_type: str
    result: float


@dataclass
class State:
    """Stores all information needed by the application."""

    data_dict: dict = field(default_factory=dict)
    columns: list = field(default_factory=list)
    calculations_history: list = field(default_factory=list)
    history_search_query: str = ""
    preview_values: dict = field(default_factory=dict)
    uploaded_filename: str = ""


# ==========================================
# 1. HOME ROUTE
# ==========================================

@route
def index(state: State) -> Page:
    """Displays the homepage and navigation options."""

    return Page(state, [
        Text("//📊 Statistical CSV Analyzer//", style="heading"),
        Text(
            "    Welcome! Upload a CSV file to analyze numerical "
            "data and calculate descriptive statistics."
        ),
        HorizontalRule(),
        Button("Go to File Upload 📂", go_to_upload),
        Button("View Calculation History 📜", history_page)
    ])


# ==========================================
# 2. INPUT ROUTE & PAGE
# ==========================================

@route
def go_to_upload(state: State) -> Page:
    """Allows the user to upload a CSV file."""

    return Page(state, [
        Text("Step 1: Upload Data Source", style="heading"),
        Text("Upload a CSV file from your device:"),
        FileUpload("csv_file"),
        Button("Upload File", upload_csv),
        Button("Back to Home", index)
    ])


@route
def upload_csv(state: State, csv_file: dict) -> Page:
    """Reads the uploaded CSV and removes columns without numeric data."""

    if not csv_file or not csv_file["content"]:
        return Page(state, [
            Text("No file uploaded. Please select a CSV file."),
            Button("Back to Upload", go_to_upload)
        ])

    try:
        data = pd.read_csv(BytesIO(csv_file["content"]))

    except Exception:
        return Page(state, [
            Text("Unable to read the uploaded file. Please check its format."),
            Button("Try Again", go_to_upload)
        ])

    # Identify columns containing at least one valid numeric value.
    numeric_columns = []

    for column in data.columns:
        converted_values = pd.to_numeric(data[column], errors="coerce")

        if converted_values.notna().any():
            numeric_columns.append(column)

    # Keep only the numeric columns.
    data = data[numeric_columns]

    # Handle files without any numeric columns.
    if len(numeric_columns) == 0:
        return Page(state, [
            Text("No numeric columns were found in this CSV file."),
            Text("Please upload a file containing numerical data."),
            Button("Upload Another File", go_to_upload)
        ])

    # Convert retained columns into numeric values.
    for column in numeric_columns:
        data[column] = pd.to_numeric(data[column], errors="coerce")

    # Update application state.
    state.data_dict = data.to_dict(orient="list")
    state.columns = list(data.columns)
    state.uploaded_filename = csv_file.get("filename", "Uploaded CSV")

    # Save one example value for each of the first five columns.
    state.preview_values = {}

    for column in state.columns[:5]:
        valid_values = data[column].dropna()

        if not valid_values.empty:
            state.preview_values[column] = valid_values.iloc[0]
        else:
            state.preview_values[column] = "No available values"

    return go_to_calculate(state)


# ==========================================
# 3. CALCULATE ROUTE & PAGE
# ==========================================


@route
def go_to_calculate(state: State) -> Page:
    """Displays numeric columns and example values from the uploaded dataset."""

    calc_options = [
        "Mean",
        "Median",
        "Mode",
        "Standard Deviation",
        "Range",
        "IQR"
    ]

    # Create individual Text components instead of nesting a list.
    output_view = [
        Text("Step 2: Setup Your Analytics", style="heading"),
        Text(f"Uploaded file: {state.uploaded_filename}"),
        Text("📋 DataFrame Preview", style="heading"),
        Text("Here are up to five numerical columns and example values:")
    ]

    # Add each preview item directly to the Page content list.
    for column, value in state.preview_values.items():
        output_view.append(
            Text(f"Column: {column} | Example value: {value}")
        )

    # Add the remaining page components.
    output_view.extend([
        HorizontalRule(),
        Text("Select a numerical column and a calculation:"),
        Text("Choose Column:"),
        SelectBox("column", state.columns),
        Text("Choose Calculation Type:"),
        SelectBox("calc_type", calc_options),
        Button("Run Analytical Model", execute_calculation),
        Button("Upload Different File", go_to_upload),
        Button("Back to Home", index)
    ])

    return Page(state, output_view)



# ==========================================
# 4. EXECUTION & RESULT ROUTE
# ==========================================

@route
def execute_calculation(
    state: State,
    column: str,
    calc_type: str
) -> Page:
    """Calculates a selected descriptive statistic."""

    values = pd.Series(state.data_dict[column]).dropna()

    if values.empty:
        return Page(state, [
            Text("This column does not contain any usable numerical values."),
            Button("Back to Calculation Menu", go_to_calculate)
        ])

    ans_value = 0.0

    if calc_type == "Mean":
        ans_value = values.mean()

    elif calc_type == "Median":
        ans_value = values.median()

    elif calc_type == "Mode":
        mode_res = values.mode()
        ans_value = mode_res.iloc[0]

    elif calc_type == "Standard Deviation":
        ans_value = values.std()

    elif calc_type == "Range":
        ans_value = values.max() - values.min()

    elif calc_type == "IQR":
        q3 = values.quantile(0.75)
        q1 = values.quantile(0.25)
        ans_value = q3 - q1

    rounded_res = round(float(ans_value), 2)

    # Create a Calculation class instance.
    new_calc = Calculation(
        column_name=column,
        calculation_type=calc_type,
        result=rounded_res
    )

    # Save the calculation in application history.
    state.calculations_history.append(new_calc)

    return show_results(state, new_calc)


@route
def show_results(state: State, active_calc: Calculation) -> Page:
    """Displays the result of a completed calculation."""

    display_str = (
        f"The {active_calc.calculation_type} of "
        f"'{active_calc.column_name}' is: {active_calc.result}"
    )

    return Page(state, [
        Text("🎯 Calculation Result", style="heading"),
        Text(display_str),
        HorizontalRule(),
        Button("Run Another Calculation", go_to_calculate),
        Button("View History Records", history_page),
        Button("Return to Home Page", index)
    ])


# ==========================================
# 5. HISTORY ROUTES & PAGE
# ==========================================

@route
def history_page(state: State) -> Page:
    """Displays calculation history and allows users to filter records."""

    output_view = [
        Text("📜 Master Calculations Logs", style="heading"),

        Text("Search history by numerical column name:"),

        TextBox(
            "search_field",
            value=state.history_search_query
        ),

        Button("Apply Search Filter", apply_history_filter),
        HorizontalRule()
    ]

    query = state.history_search_query.strip().lower()
    has_results = False

    # Iterate through the Calculation class instances.
    for calc_record in state.calculations_history:

        if query == "" or query in calc_record.column_name.lower():

            has_results = True

            log_item = (
                f"Column: {calc_record.column_name} | "
                f"Metric: {calc_record.calculation_type} | "
                f"Result: {calc_record.result}"
            )

            output_view.append(Text(log_item))

    if not has_results:
        output_view.append(
            Text("No calculation records found.")
        )

    output_view.append(HorizontalRule())
    output_view.append(Button("Back to Home Menu", index))

    return Page(state, output_view)


@route
def apply_history_filter(
    state: State,
    search_field: str
) -> Page:
    """Updates the history search query."""

    state.history_search_query = search_field

    return history_page(state)


# ==========================================
# 6. DATASET INFORMATION ROUTE
# ==========================================

@route
def dataset_information(state: State) -> Page:
    """Displays information about the currently uploaded dataset."""

    output_view = [
        Text("📊 Dataset Information", style="heading"),
        Text(f"Uploaded file: {state.uploaded_filename}"),
        Text(f"Number of numerical columns: {len(state.columns)}"),
        HorizontalRule()
    ]

    for column in state.columns:
        values = pd.Series(state.data_dict[column]).dropna()

        output_view.append(
            Text(f"{column}: {len(values)} valid numerical values")
        )

    output_view.append(Button("Back to Calculations", go_to_calculate))
    output_view.append(Button("Home", index))

    return Page(state, output_view)


# ==========================================
# 7. CLEAR HISTORY ROUTE
# ==========================================

@route
def clear_history(state: State) -> Page:
    """Clears previous calculations from the history."""

    state.calculations_history = []
    state.history_search_query = ""

    return Page(state, [
        Text("Calculation history has been cleared."),
        Button("View History", history_page),
        Button("Home", index)
    ])
"""
set_site_information(
    "Grace Nguyen",
    "Dataset analyzer for water-related datasets",
    "Dataset analyzer"
)
"""
# ==========================================
# START SERVER
# ==========================================

start_server(State())

