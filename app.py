import streamlit as st
import pandas as pd
import io

st.set_page_config(page_title="Data Explorer", layout="wide")
st.title("📊 Interactive CSV Data Explorer")

st.markdown("Upload a CSV file to explore its contents, view statistics, and visualize the data.")

uploaded_file = st.file_uploader("Upload your CSV dataset", type="csv")

if uploaded_file is not None:
    # 1. File Size Check (Security / DoS Prevention)
    MAX_SIZE_MB = 200
    file_size_mb = uploaded_file.size / (1024 * 1024)
    
    if file_size_mb > MAX_SIZE_MB:
        st.error(f"File is too large ({file_size_mb:.2f} MB). Please upload a file smaller than {MAX_SIZE_MB} MB.")
        st.stop()

    # 2. Data Processing with Caching
    # Note: We keep UI elements (like st.error) OUTSIDE the cached function 
    # to prevent Streamlit caching warnings and side-effects.
    @st.cache_data
    def process_data(file_bytes: bytes, file_name: str) -> tuple:
        df = pd.read_csv(io.BytesIO(file_bytes))
        if df.empty:
            raise ValueError("The uploaded CSV file is empty.")
        
        original_rows = len(df)
        df = df.dropna()
        dropped_rows = original_rows - len(df)
        
        return df, dropped_rows

    # Call the cached function and handle errors in the main execution flow
    try:
        df, dropped_rows = process_data(uploaded_file.getvalue(), uploaded_file.name)
    except pd.errors.EmptyDataError:
        st.error("Error: The CSV file is empty.")
        st.stop()
    except pd.errors.ParserError:
        st.error("Error: Could not parse the file. Please ensure it is a valid CSV.")
        st.stop()
    except ValueError as ve:
        st.error(f"Error: {str(ve)}")
        st.stop()
    except Exception as e:
        st.error(f"An unexpected error occurred: {str(e)}")
        st.stop()

    # 3. Display Metrics
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Rows", df.shape[0])
    col2.metric("Total Columns", df.shape[1])
    col3.metric("Missing Values (After Clean)", df.isnull().sum().sum())

    if dropped_rows > 0:
        st.warning(f"⚠️ {dropped_rows} rows with missing values were removed to ensure clean calculations.")

    st.subheader("Dataset Preview")
    st.dataframe(df.head(20))

    st.subheader("Summary Statistics")
    st.dataframe(df.describe())

    # 4. Visualization
    st.subheader("Visualize Data")
    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    
    if len(numeric_cols) >= 2:
        x_col = st.selectbox("Select X-axis", numeric_cols)
        y_col = st.selectbox("Select Y-axis", [c for c in numeric_cols if c != x_col])
        st.scatter_chart(df, x=x_col, y=y_col)
    elif len(numeric_cols) == 1:
        st.line_chart(df[numeric_cols[0]])
    else:
        st.warning("No numeric columns found to generate charts.")      