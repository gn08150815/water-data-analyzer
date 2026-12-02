# drafter-deployment-template-v1
Your first Drafter website!
Additional Technical Documentation
1. Pandas Library
This project uses the Pandas library to read, organize, and analyze CSV files.
Pandas was used because it provides tools for working with tabular data, such as DataFrames and Series.
The following Pandas functions are used:
pd.read_csv(): Reads the uploaded CSV file and converts it into a DataFrame.
pd.to_numeric(): Attempts to convert column values into numerical data.
errors="coerce": Converts values that cannot be interpreted as numbers into missing values (NaN).
.notna().any(): Checks whether a column contains at least one valid numerical value.
.dropna(): Removes missing values before performing calculations.
.mean(), .median(), .mode(), and .std(): Calculate descriptive statistics.
.quantile(): Calculates quartiles for the interquartile range.
These functions allow the program to process different CSV files without requiring users to manually identify or clean numerical columns.
2. BytesIO and File Processing
The program uses BytesIO from Python's io library.
When a user uploads a CSV file, Drafter provides its contents as bytes. BytesIO allows these bytes to be treated like a file so that Pandas can read them using pd.read_csv().
This avoids having to save the uploaded file permanently to the computer.
3. Dataclasses
The project uses Python's dataclass decorator to organize information into structured objects.
There are two dataclasses:
Calculation: Stores the column name, calculation type, and result of an individual calculation.
State: Stores the application's current information, including uploaded data, available columns, calculation history, search information, and preview values.
Dataclasses automatically generate useful methods such as an initializer (__init__), reducing the amount of repetitive code required.
4. Default Factory
The field(default_factory=...) feature is used in the State dataclass.
For example:
calculations_history: list = field(default_factory=list)
This ensures that every new State object receives its own independent list.
Without a default factory, mutable objects such as lists and dictionaries could unintentionally be shared between different instances.
5. Type Conversion and Missing Values
The program uses automatic type conversion to identify numerical columns.
The pd.to_numeric() function attempts to interpret each column's values as numbers. If a value cannot be converted, it becomes NaN because of the errors="coerce" setting.
The program then checks whether at least one valid numerical value exists.
Columns without any numerical values are removed automatically. Missing values in retained columns are ignored when performing statistical calculations.
6. Statistical Calculations
The program supports six descriptive statistical calculations:
Mean: The average of the numerical values.
Median: The middle value after sorting the data.
Mode: The most frequently occurring value.
Standard Deviation: Measures the spread of values around the mean.
Range: The difference between the maximum and minimum values.
Interquartile Range (IQR): The difference between the third quartile and first quartile.
The calculations are performed using Pandas Series methods.
7. Application State Management
Drafter uses the State dataclass to maintain information as users navigate between pages.
The application updates its state when users upload files, perform calculations, search calculation history, and clear previous calculations.
The calculation history is stored as a list of Calculation class instances, allowing the application to access each calculation's individual attributes.
8. External Libraries
The project requires the following libraries:
drafter
pandas
Python's built-in dataclasses and io libraries are also used.
Install the external libraries with:
pip install drafter pandas
9. Design Limitations
The program is designed for CSV files containing numerical data.
Columns containing no valid numerical values are automatically excluded. Columns containing a mixture of numerical and non-numerical values are retained, with invalid entries treated as missing values.
The preview displays up to five numerical columns and one available example value per column.

