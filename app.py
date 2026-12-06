
# Import Flask tools:
# Flask creates the web application.
# render_template displays an HTML page from the templates folder.
# request reads data submitted by the user through a form.
from flask import Flask, render_template, request

# statistics provides ready-made statistical calculations such as mean and median.
import statistics

# Counter counts how many times each value appears (used to find the mode).
from collections import Counter

# Create the Flask application. __name__ helps Flask locate project resources.
app = Flask(__name__)


# HOME PAGE
# The @app.route decorator connects the website's home URL (/) to this function.
@app.route("/")
def home():
    return render_template("index.html")


# SELECT DATA TYPE PAGE
# This URL opens the page where the user chooses the type of statistical data.
@app.route("/select-data")
def select_data():
    return render_template("analysis.html")


# ABOUT PAGE
# This route displays information about the project and its developers.
@app.route("/about")
def about():
    return render_template("about.html")


# FORMAT NUMBERS
# Display a number with up to four decimal places.
# Remove unnecessary zeros at the end (for example, 5.5000 becomes 5.5).
def fmt(value):
    return f"{value:.4f}".rstrip("0").rstrip(".")


# INDIVIDUAL DATA CALCULATOR
# GET displays the calculator form; POST processes the submitted data.
@app.route("/calculator/individual", methods=["GET", "POST"])
def individual_calculator():

    # Store calculated answers, working steps, the user's input, and any error message.
    results = {}
    calculation_steps = []
    entered_data = ""
    error = None

    if request.method == "POST":

        # Read the comma-separated data and the selected calculation checkboxes.
        entered_data = request.form.get("data", "")
        calculations = request.form.getlist("calculations")

        try:

            # Convert each non-empty entered value into a number (float).
            # strip() removes extra spaces around each value.
            data = [
                float(x.strip())
                for x in entered_data.split(",")
                if x.strip()
            ]

            if not data:
                raise ValueError("Please enter valid data.")

            if not calculations:
                raise ValueError("Please select at least one calculation.")

            # N is the number of observations; total is their sum.
            # A sorted copy is needed for median, quartiles, deciles, and percentiles.
            n = len(data)
            total = sum(data)
            sorted_data = sorted(data)

            # Calculate the arithmetic mean and median using Python's statistics module.
            mean = statistics.mean(data)
            median = statistics.median(data)

            # PERCENTILE FUNCTION WITH INTERPOLATION
            # Find a percentile at proportion p (for example, 0.25 means the 25th percentile).
            # If its position falls between two observations, interpolate between them.
            def percentile(values, p):

                n_values = len(values)

                if n_values == 1:
                    return values[0]

                position = (n_values - 1) * p

                lower = int(position)
                upper = min(lower + 1, n_values - 1)

                fraction = position - lower

                value = (
                    values[lower]
                    + fraction * (values[upper] - values[lower])
                )

                return value

            # POSITION DETAILS
            # Build a readable explanation showing the position and interpolation for a quantile.
            def position_working(p, label):

                position = (n - 1) * p
                lower = int(position)
                upper = min(lower + 1, n - 1)
                fraction = position - lower

                first = sorted_data[lower]
                second = sorted_data[upper]

                value = percentile(sorted_data, p)

                return (
                    f"{label}:\n"
                    f"Position = (N - 1) × {p}\n"
                    f"Position = ({n} - 1) × {p} = {fmt(position)}\n"
                    f"Lower value = {fmt(first)}\n"
                    f"Upper value = {fmt(second)}\n"
                    f"Interpolated value = {fmt(value)}"
                )

            # MEAN
            # Arithmetic mean = sum of all observations divided by the number of observations.
            if "mean" in calculations:

                results["Mean"] = fmt(mean)

                calculation_steps.append({
                    "title": "Arithmetic Mean",
                    "formula": "Mean = Σx / N",
                    "working": (
                        f"Step 1: Write the formula\n"
                        f"Mean = Σx / N\n\n"
                        f"Step 2: Calculate the sum of values\n"
                        f"Σx = {' + '.join(map(fmt, data))}\n"
                        f"Σx = {fmt(total)}\n\n"
                        f"Step 3: Count the observations\n"
                        f"N = {n}\n\n"
                        f"Step 4: Substitute the values\n"
                        f"Mean = {fmt(total)} / {n}\n\n"
                        f"Step 5: Calculate\n"
                        f"Mean = {fmt(mean)}"
                    )
                })

            # MEDIAN
            # The middle value of sorted data; for an even count, average the two middle values.
            if "median" in calculations:

                results["Median"] = fmt(median)

                if n % 2 == 1:
                    middle = (n + 1) // 2
                    median_working = (
                        f"Step 1: Arrange data in ascending order\n"
                        f"{sorted_data}\n\n"
                        f"Step 2: Apply the formula\n"
                        f"Median position = (N + 1) / 2\n"
                        f"= ({n} + 1) / 2\n"
                        f"= {middle}\n\n"
                        f"Step 3: Select the middle observation\n"
                        f"Median = {fmt(median)}"
                    )
                else:
                    median_working = (
                        f"Step 1: Arrange data in ascending order\n"
                        f"{sorted_data}\n\n"
                        f"Step 2: Apply the formula\n"
                        f"Median = [x(N/2) + x(N/2 + 1)] / 2\n\n"
                        f"Step 3: Select the two middle values\n"
                        f"Median = ({fmt(sorted_data[n//2-1])} + "
                        f"{fmt(sorted_data[n//2])}) / 2\n\n"
                        f"Step 4: Calculate\n"
                        f"Median = {fmt(median)}"
                    )

                calculation_steps.append({
                    "title": "Median",
                    "formula": "Odd N: x[(N+1)/2] | Even N: [x(N/2) + x(N/2+1)] / 2",
                    "working": median_working
                })

            # MODE
            # Count occurrences of every value and select the value(s) with the highest count.
            if "mode" in calculations:

                frequency = Counter(data)
                maximum = max(frequency.values())

                modes = [
                    value for value, count in frequency.items()
                    if count == maximum
                ]

                if maximum == 1:
                    mode_answer = "No mode (all values occur once)"
                else:
                    mode_answer = ", ".join(map(fmt, modes))

                results["Mode"] = mode_answer

                frequency_working = "\n".join(
                    f"{fmt(value)} occurs {count} time(s)"
                    for value, count in sorted(frequency.items())
                )

                calculation_steps.append({
                    "title": "Mode",
                    "formula": "Mode = Value having the highest frequency",
                    "working": (
                        f"Step 1: Count the frequency of each value\n"
                        f"{frequency_working}\n\n"
                        f"Step 2: Find the highest frequency\n"
                        f"Highest frequency = {maximum}\n\n"
                        f"Step 3: Identify the mode\n"
                        f"Mode = {mode_answer}"
                    )
                })

            # QUARTILES
            # Divide the ordered data into four parts: Q1, Q2, and Q3.
            if "quartiles" in calculations:

                quartile_values = []

                for i in range(1, 4):
                    value = percentile(sorted_data, i / 4)
                    quartile_values.append(value)
                    results[f"Q{i}"] = fmt(value)

                calculation_steps.append({
                    "title": "Quartiles",
                    "formula": "Position = (N - 1) × k/4, where k = 1, 2, 3",
                    "working": (
                        f"Step 1: Arrange data in ascending order\n"
                        f"{sorted_data}\n\n"
                        f"Step 2: Apply the interpolation formula\n"
                        f"Position = (N - 1) × k/4\n\n"
                        + "\n\n".join(
                            position_working(i / 4, f"Q{i}")
                            for i in range(1, 4)
                        )
                    )
                })

            # DECILES
            # Divide the ordered data into ten parts, producing D1 through D9.
            if "deciles" in calculations:

                for i in range(1, 10):
                    value = percentile(sorted_data, i / 10)
                    results[f"D{i}"] = fmt(value)

                calculation_steps.append({
                    "title": "Deciles",
                    "formula": "Position = (N - 1) × k/10, where k = 1 to 9",
                    "working": (
                        f"Step 1: Arrange data in ascending order\n"
                        f"{sorted_data}\n\n"
                        f"Step 2: Apply the decile position formula\n"
                        f"Position = (N - 1) × k/10\n\n"
                        f"Step 3: Calculate each decile using linear interpolation\n"
                        + "\n\n".join(
                            f"D{i} = {fmt(percentile(sorted_data, i / 10))}"
                            for i in range(1, 10)
                        )
                    )
                })

            # PERCENTILES
            # Divide the ordered data into 100 parts, producing P1 through P99.
            if "percentiles" in calculations:

                for i in range(1, 100):
                    value = percentile(sorted_data, i / 100)
                    results[f"P{i}"] = fmt(value)

                calculation_steps.append({
                    "title": "Percentiles",
                    "formula": "Position = (N - 1) × k/100, where k = 1 to 99",
                    "working": (
                        f"Step 1: Arrange data in ascending order\n"
                        f"{sorted_data}\n\n"
                        f"Step 2: Apply the percentile formula\n"
                        f"Position = (N - 1) × k/100\n\n"
                        f"Step 3: Calculate P1 to P99 using linear interpolation.\n"
                        f"All 99 calculated values are displayed in the results."
                    )
                })

            # MEAN DEVIATION
            # Average of the absolute distances of observations from the mean and median.
            md_mean = sum(abs(x - mean) for x in data) / n
            md_median = sum(abs(x - median) for x in data) / n

            if "deviation" in calculations:

                results["MD about Mean"] = fmt(md_mean)
                results["MD about Median"] = fmt(md_median)

                calculation_steps.append({
                    "title": "Mean Deviation about Mean",
                    "formula": "MD = Σ|x - Mean| / N",
                    "working": (
                        f"Step 1: Find the mean\n"
                        f"Mean = {fmt(mean)}\n\n"
                        f"Step 2: Calculate absolute deviations\n"
                        + "\n".join(
                            f"|{fmt(x)} - {fmt(mean)}| = {fmt(abs(x-mean))}"
                            for x in data
                        )
                        + f"\n\nStep 3: Find the sum of deviations\n"
                        f"Σ|x - Mean| = {fmt(sum(abs(x-mean) for x in data))}\n\n"
                        f"Step 4: Divide by N\n"
                        f"MD = {fmt(md_mean)}"
                    )
                })

                calculation_steps.append({
                    "title": "Mean Deviation about Median",
                    "formula": "MD = Σ|x - Median| / N",
                    "working": (
                        f"Step 1: Find the median\n"
                        f"Median = {fmt(median)}\n\n"
                        f"Step 2: Calculate absolute deviations\n"
                        + "\n".join(
                            f"|{fmt(x)} - {fmt(median)}| = {fmt(abs(x-median))}"
                            for x in data
                        )
                        + f"\n\nStep 3: Find the sum of deviations\n"
                        f"Σ|x - Median| = {fmt(sum(abs(x-median) for x in data))}\n\n"
                        f"Step 4: Divide by N\n"
                        f"MD = {fmt(md_median)}"
                    )
                })

            # COEFFICIENT OF MEAN DEVIATION
            # Divide mean deviation by the absolute value of the selected central value.
            if "coefficient" in calculations:

                coefficient_mean = (
                    md_mean / abs(mean) if mean != 0 else None
                )

                coefficient_median = (
                    md_median / abs(median) if median != 0 else None
                )

                results["Coefficient about Mean"] = (
                    fmt(coefficient_mean)
                    if coefficient_mean is not None else "Undefined"
                )

                results["Coefficient about Median"] = (
                    fmt(coefficient_median)
                    if coefficient_median is not None else "Undefined"
                )

                calculation_steps.append({
                    "title": "Coefficient of Mean Deviation",
                    "formula": "Coefficient = Mean Deviation / |Mean or Median|",
                    "working": (
                        f"Step 1: Coefficient about Mean\n"
                        f"= {fmt(md_mean)} / |{fmt(mean)}|\n"
                        f"= {results['Coefficient about Mean']}\n\n"
                        f"Step 2: Coefficient about Median\n"
                        f"= {fmt(md_median)} / |{fmt(median)}|\n"
                        f"= {results['Coefficient about Median']}"
                    )
                })

        # Show validation/calculation errors on the page instead of stopping the application.
        except (ValueError, ZeroDivisionError) as e:
            error = str(e)

    return render_template(
        "calculator.html",
        results=results,
        calculation_steps=calculation_steps,
        entered_data=entered_data,
        error=error
    )



# UNGROUPED FREQUENCY DISTRIBUTION CALCULATOR
# Each row contains one value (x) and its frequency (f).
# GET displays the form; POST calculates results from the submitted rows.
@app.route("/calculator/ungrouped", methods=["GET", "POST"])
def ungrouped_calculator():

    if request.method == "POST":

        try:
            # getlist() reads all repeated input fields from the table in the HTML form.
            values_input = request.form.getlist("values")
            frequencies_input = request.form.getlist("frequencies")
            calculations = request.form.getlist("calculations")

            # Store valid (value, frequency) pairs in this list.
            # zip() processes the value and frequency fields row by row.
            data = []

            for x, f in zip(values_input, frequencies_input):
                if x.strip() == "" and f.strip() == "":
                    continue

                if x.strip() == "" or f.strip() == "":
                    raise ValueError("Enter both value and frequency.")

                value = float(x)
                frequency = int(f)

                if frequency < 0:
                    raise ValueError("Frequency cannot be negative.")

                if frequency > 0:
                    data.append((value, frequency))

            if not data:
                raise ValueError("Please enter at least one value with frequency greater than zero.")

            # Sort rows by the value so the observations are in ascending order.
            data.sort(key=lambda item: item[0])

            # Σf is the total number of observations.
            # Σfx is the sum of each value multiplied by its frequency.
            total_f = sum(f for x, f in data)
            total_fx = sum(x * f for x, f in data)

            if total_f == 0:
                raise ValueError("Total frequency must be greater than zero.")

            # Expand the frequency table into individual observations.
            # Example: (5, 3) becomes [5, 5, 5]; this makes median/quantile positions easier.
            expanded = []
            for x, f in data:
                expanded.extend([x] * f)

            # Calculate mean using Σfx / Σf.
            # The expanded list is already sorted because the frequency table was sorted.
            n = total_f
            mean = total_fx / n
            median = (expanded[(n - 1) // 2] + expanded[n // 2]) / 2

            results = {}
            calculation_steps = []

            # MEAN
            # For grouped data, use each class midpoint: Mean = Σfx / Σf.
            if "mean" in calculations:
                fx_work = "\n".join(
                    f"{fmt(x)} × {f} = {fmt(x * f)}"
                    for x, f in data
                )

                calculation_steps.append({
                    "title": "Arithmetic Mean",
                    "formula": "Mean = Σfx / Σf",
                    "working": (
                        "Step 1: Calculate f × x for every value\n"
                        f"{fx_work}\n\n"
                        f"Step 2: Σfx = {fmt(total_fx)}\n"
                        f"Step 3: Σf = {n}\n"
                        f"Step 4: Mean = {fmt(total_fx)} / {n}\n"
                        f"Step 5: Mean = {fmt(mean)}"
                    )
                })
                results["Mean"] = fmt(mean)

            # MEDIAN
            # Locate the N/2 position, identify its median class, then apply the grouped formula.
            if "median" in calculations:
                calculation_steps.append({
                    "title": "Median",
                    "formula": "Median = Middle value of the ordered observations",
                    "working": (
                        f"Step 1: Total frequency N = {n}\n"
                        f"Step 2: Arrange observations using their frequencies\n"
                        f"Expanded observations: {', '.join(fmt(x) for x in expanded)}\n"
                        f"Step 3: Find the middle position(s)\n"
                        f"Median = {fmt(median)}"
                    )
                })
                results["Median"] = fmt(median)

            # MODE
            # The class with the largest frequency is the modal class.
            # f1 = modal frequency, f0 = previous frequency, and f2 = next frequency.
            if "mode" in calculations:
                max_frequency = max(f for x, f in data)
                modes = [x for x, f in data if f == max_frequency]

                calculation_steps.append({
                    "title": "Mode",
                    "formula": "Mode = Value having the highest frequency",
                    "working": (
                        f"Step 1: Highest frequency = {max_frequency}\n"
                        f"Step 2: Value(s) with highest frequency = "
                        f"{', '.join(fmt(x) for x in modes)}\n"
                        f"Step 3: Mode = {', '.join(fmt(x) for x in modes)}"
                    )
                })
                results["Mode"] = ", ".join(fmt(x) for x in modes)

            # Quartiles, deciles and percentiles
            def position_value(p):
                position = (n - 1) * p
                lower = int(position)
                upper = min(lower + 1, n - 1)
                fraction = position - lower
                return expanded[lower] + fraction * (
                    expanded[upper] - expanded[lower]
                )

            if "quartiles" in calculations:
                q_values = [position_value(i / 4) for i in range(1, 4)]
                results["Quartiles"] = ", ".join(fmt(x) for x in q_values)
                calculation_steps.append({
                    "title": "Quartiles",
                    "formula": "Qk position = (N - 1) × k/4",
                    "working": "\n".join(
                        f"Q{i}: Position = ({n} - 1) × {i}/4; "
                        f"Q{i} = {fmt(value)}"
                        for i, value in enumerate(q_values, start=1)
                    )
                })

            if "deciles" in calculations:
                d_values = [position_value(i / 10) for i in range(1, 10)]
                results["Deciles"] = ", ".join(fmt(x) for x in d_values)
                calculation_steps.append({
                    "title": "Deciles",
                    "formula": "Dk position = (N - 1) × k/10",
                    "working": "\n".join(
                        f"D{i}: Position = ({n} - 1) × {i}/10; "
                        f"D{i} = {fmt(value)}"
                        for i, value in enumerate(d_values, start=1)
                    )
                })

            if "percentiles" in calculations:
                p_values = [position_value(i / 100) for i in range(1, 100)]
                results["Percentiles"] = ", ".join(fmt(x) for x in p_values)
                calculation_steps.append({
                    "title": "Percentiles",
                    "formula": "Pk position = (N - 1) × k/100",
                    "working": (
                        "Percentiles P1 to P99 are calculated using the formula:\n"
                        "Pk position = (N - 1) × k/100\n"
                        f"Examples: P25 = {fmt(position_value(0.25))}, "
                        f"P50 = {fmt(position_value(0.50))}, "
                        f"P75 = {fmt(position_value(0.75))}"
                    )
                })

            # MEAN DEVIATION AND COEFFICIENT
            # Calculate weighted absolute deviations; frequency tells how many times each
            # value contributes to the total deviation.
            if "deviation" in calculations or "coefficient" in calculations:
                mean_deviation_sum = sum(
                    f * abs(x - mean) for x, f in data
                )
                median_deviation_sum = sum(
                    f * abs(x - median) for x, f in data
                )

                md_mean = mean_deviation_sum / n
                md_median = median_deviation_sum / n

                deviation_work = "\n".join(
                    f"|{fmt(x)} - {fmt(mean)}| × {f} = "
                    f"{fmt(abs(x - mean) * f)}"
                    for x, f in data
                )

                if "deviation" in calculations:
                    results["Mean Deviation (Mean)"] = fmt(md_mean)
                    results["Mean Deviation (Median)"] = fmt(md_median)

                    calculation_steps.append({
                        "title": "Mean Deviation",
                        "formula": "MD = Σf|x - A| / Σf",
                        "working": (
                            "Taking A as the mean:\n"
                            f"{deviation_work}\n"
                            f"Σf|x - Mean| = {fmt(mean_deviation_sum)}\n"
                            f"MD = {fmt(mean_deviation_sum)} / {n}\n"
                            f"MD = {fmt(md_mean)}\n\n"
                            "Taking A as the median:\n"
                            f"Σf|x - Median| = {fmt(median_deviation_sum)}\n"
                            f"MD = {fmt(median_deviation_sum)} / {n}\n"
                            f"MD = {fmt(md_median)}"
                        )
                    })

                if "coefficient" in calculations:
                    coeff_mean = md_mean / abs(mean) if mean != 0 else None
                    coeff_median = md_median / abs(median) if median != 0 else None

                    results["Coefficient of MD (Mean)"] = (
                        fmt(coeff_mean) if coeff_mean is not None else "Undefined (Mean is zero)"
                    )
                    results["Coefficient of MD (Median)"] = (
                        fmt(coeff_median) if coeff_median is not None else "Undefined (Median is zero)"
                    )

                    calculation_steps.append({
                        "title": "Coefficient of Mean Deviation",
                        "formula": "Coefficient = Mean Deviation / Central Value",
                        "working": (
                            f"Coefficient about Mean = {fmt(md_mean)} / {fmt(mean)}\n"
                            f"= {results['Coefficient of MD (Mean)']}\n\n"
                            f"Coefficient about Median = {fmt(md_median)} / {fmt(median)}\n"
                            f"= {results['Coefficient of MD (Median)']}"
                        )
                    })

            # Send results, step-by-step working, and entered rows back to the HTML page.
            return render_template(
                "ungrouped.html",
                results=results,
                calculation_steps=calculation_steps,
                entered_data=data
            )

        except (ValueError, TypeError) as e:
            return render_template("ungrouped.html", error=str(e))

    return render_template("ungrouped.html")


# GROUPED FREQUENCY DISTRIBUTION CALCULATOR
# Each row represents a class interval with a lower limit, upper limit, and frequency.
# GET displays the form; POST validates the intervals and performs grouped calculations.
@app.route("/calculator/grouped", methods=["GET", "POST"])
def grouped_calculator():

    if request.method == "POST":
        try:
            lower_input = request.form.getlist("lower_limits")
            upper_input = request.form.getlist("upper_limits")
            frequency_input = request.form.getlist("frequencies")
            calculations = request.form.getlist("calculations")

            if not calculations:
                raise ValueError("Please select at least one calculation.")

            # Store each valid class interval and its calculated statistical fields.
            # zip() reads the lower limit, upper limit, and frequency from matching rows.
            data = []

            for lower, upper, frequency in zip(
                lower_input, upper_input, frequency_input
            ):
                lower = lower.strip()
                upper = upper.strip()
                frequency = frequency.strip()

                if not lower and not upper and not frequency:
                    continue

                if not lower or not upper or not frequency:
                    raise ValueError("Please fill all three fields in each used row.")

                L = float(lower)
                U = float(upper)
                f = int(frequency)

                if U <= L:
                    raise ValueError("Upper boundary must be greater than lower boundary.")

                if f < 0:
                    raise ValueError("Frequency cannot be negative.")

                if f > 0:
                    # L = lower boundary, U = upper boundary, f = frequency.
                    # x is the class midpoint and h is the class width.
                    data.append({
                        "L": L,
                        "U": U,
                        "f": f,
                        "x": (L + U) / 2,
                        "h": U - L
                    })

            if not data:
                raise ValueError("Please enter valid class intervals and frequencies.")

            # Arrange class intervals by their lower boundary.
            data.sort(key=lambda item: item["L"])

            for i in range(1, len(data)):
                if data[i]["L"] < data[i - 1]["U"]:
                    raise ValueError("Class intervals must not overlap.")

            # Calculate total frequency (Σf) and sum of frequency × midpoint (Σfx).
            total_f = sum(item["f"] for item in data)
            total_fx = sum(item["f"] * item["x"] for item in data)

            if total_f == 0:
                raise ValueError("Total frequency must be greater than zero.")

            n = total_f
            mean = total_fx / n

            # Build cumulative frequency (cf) and the values displayed in the results table.
            cumulative = 0
            grouped_table = []

            for item in data:
                cumulative += item["f"]
                item["cf"] = cumulative
                item["fx"] = item["f"] * item["x"]

                grouped_table.append({
                    "interval": f"{fmt(item['L'])} - {fmt(item['U'])}",
                    "f": item["f"],
                    "x": fmt(item["x"]),
                    "fx": fmt(item["fx"]),
                    "cf": item["cf"]
                })

            results = {}
            calculation_steps = []

            # HELPER FUNCTION: LOCATE THE CLASS CONTAINING A POSITION
            # Find the first value whose cumulative frequency reaches the requested position.
            def locate_class(position):
                previous_cf = 0

                for item in data:
                    if item["cf"] >= position:
                        return item, previous_cf

                    previous_cf = item["cf"]

                return data[-1], data[-2]["cf"] if len(data) > 1 else 0

            # HELPER FUNCTION: GROUPED QUARTILE / DECILE / PERCENTILE
            # Apply the grouped interpolation formula:
            # Value = L + [(position - previous cf) / f] × h.
            def grouped_quantile(position):
                item, previous_cf = locate_class(position)

                return (
                    item["L"]
                    + ((position - previous_cf) / item["f"]) * item["h"]
                )

            # Mean
            if "mean" in calculations:
                fx_work = "\n".join(
                    f"{fmt(item['x'])} × {item['f']} = {fmt(item['fx'])}"
                    for item in data
                )

                calculation_steps.append({
                    "title": "Arithmetic Mean",
                    "formula": "Mean = Σfx / Σf",
                    "working": (
                        "Step 1: Calculate the midpoint of each class\n"
                        "x = (Lower boundary + Upper boundary) / 2\n\n"
                        "Step 2: Calculate f × x\n"
                        f"{fx_work}\n\n"
                        f"Step 3: Σfx = {fmt(total_fx)}\n"
                        f"Step 4: Σf = {n}\n"
                        f"Step 5: Mean = {fmt(total_fx)} / {n}\n"
                        f"Mean = {fmt(mean)}"
                    )
                })

                results["Mean"] = fmt(mean)

            # Median
            if "median" in calculations:
                position = n / 2
                item, previous_cf = locate_class(position)
                median = grouped_quantile(position)

                results["Median"] = fmt(median)

                calculation_steps.append({
                    "title": "Median",
                    "formula": "Median = L + [(N/2 - cf) / f] × h",
                    "working": (
                        f"Step 1: Total frequency N = {n}\n"
                        f"Step 2: Calculate N/2 = {n}/2 = {fmt(position)}\n"
                        f"Step 3: Identify median class = "
                        f"{fmt(item['L'])} - {fmt(item['U'])}\n"
                        f"L = {fmt(item['L'])}\n"
                        f"cf = {previous_cf}\n"
                        f"f = {item['f']}\n"
                        f"h = {fmt(item['h'])}\n\n"
                        f"Step 4: Substitute values\n"
                        f"Median = {fmt(item['L'])} + "
                        f"[({fmt(position)} - {previous_cf}) / {item['f']}] "
                        f"× {fmt(item['h'])}\n\n"
                        f"Step 5: Median = {fmt(median)}"
                    )
                })

            # Mode
            if "mode" in calculations:
                modal_index = max(
                    range(len(data)),
                    key=lambda i: data[i]["f"]
                )

                modal = data[modal_index]
                f1 = modal["f"]
                f0 = data[modal_index - 1]["f"] if modal_index > 0 else 0
                f2 = data[modal_index + 1]["f"] if modal_index < len(data) - 1 else 0

                denominator = 2 * f1 - f0 - f2

                if denominator == 0:
                    mode = None
                    mode_text = "Undefined (mode formula denominator is zero)"
                else:
                    mode = modal["L"] + (
                        (f1 - f0) / denominator
                    ) * modal["h"]
                    mode_text = fmt(mode)

                results["Mode"] = mode_text

                calculation_steps.append({
                    "title": "Mode",
                    "formula": "Mode = L + [(f1 - f0) / (2f1 - f0 - f2)] × h",
                    "working": (
                        f"Step 1: Modal class = {fmt(modal['L'])} - {fmt(modal['U'])}\n"
                        f"Step 2: L = {fmt(modal['L'])}\n"
                        f"f1 = {f1}\n"
                        f"f0 = {f0}\n"
                        f"f2 = {f2}\n"
                        f"h = {fmt(modal['h'])}\n\n"
                        f"Step 3: Substitute values\n"
                        f"Mode = {fmt(modal['L'])} + "
                        f"[({f1} - {f0}) / (2 × {f1} - {f0} - {f2})] "
                        f"× {fmt(modal['h'])}\n\n"
                        f"Step 4: Mode = {mode_text}"
                    )
                })

            # QUARTILES
            # Find positions N/4, 2N/4, and 3N/4 and calculate each value in its class.
            if "quartiles" in calculations:
                q_values = []

                for k in range(1, 4):
                    position = k * n / 4
                    value = grouped_quantile(position)
                    q_values.append(value)

                results["Quartiles"] = ", ".join(
                    f"Q{i} = {fmt(value)}"
                    for i, value in enumerate(q_values, start=1)
                )

                calculation_steps.append({
                    "title": "Quartiles",
                    "formula": "Qk = L + [(kN/4 - cf) / f] × h",
                    "working": "\n\n".join(
                        f"Q{k}: Position = {k} × {n}/4 = {fmt(k*n/4)}\n"
                        f"Q{k} = {fmt(value)}"
                        for k, value in enumerate(q_values, start=1)
                    )
                })

            # DECILES
            # Find positions kN/10 for k = 1 through 9.
            if "deciles" in calculations:
                d_values = []

                for k in range(1, 10):
                    position = k * n / 10
                    d_values.append(grouped_quantile(position))

                results["Deciles"] = ", ".join(
                    f"D{i} = {fmt(value)}"
                    for i, value in enumerate(d_values, start=1)
                )

                calculation_steps.append({
                    "title": "Deciles",
                    "formula": "Dk = L + [(kN/10 - cf) / f] × h",
                    "working": "\n\n".join(
                        f"D{k}: Position = {k} × {n}/10 = {fmt(k*n/10)}\n"
                        f"D{k} = {fmt(value)}"
                        for k, value in enumerate(d_values, start=1)
                    )
                })

            # PERCENTILES
            # Find positions kN/100 for k = 1 through 99.
            if "percentiles" in calculations:
                p_values = [
                    grouped_quantile(k * n / 100)
                    for k in range(1, 100)
                ]

                results["Percentiles"] = (
                    f"P1 = {fmt(p_values[0])}, "
                    f"P25 = {fmt(p_values[24])}, "
                    f"P50 = {fmt(p_values[49])}, "
                    f"P75 = {fmt(p_values[74])}, "
                    f"P99 = {fmt(p_values[98])}"
                )

                calculation_steps.append({
                    "title": "Percentiles",
                    "formula": "Pk = L + [(kN/100 - cf) / f] × h",
                    "working": (
                        "Percentiles P1 to P99 are calculated using the grouped "
                        "percentile formula.\n\n"
                        f"P1 = {fmt(p_values[0])}\n"
                        f"P25 = {fmt(p_values[24])}\n"
                        f"P50 = {fmt(p_values[49])}\n"
                        f"P75 = {fmt(p_values[74])}\n"
                        f"P99 = {fmt(p_values[98])}"
                    )
                })

            # MEAN DEVIATION AND ITS COEFFICIENT
            # Use class midpoints and frequencies to calculate weighted absolute deviations.
            if "deviation" in calculations or "coefficient" in calculations:

                md_mean_sum = sum(
                    item["f"] * abs(item["x"] - mean)
                    for item in data
                )

                median_value = grouped_quantile(n / 2)

                md_median_sum = sum(
                    item["f"] * abs(item["x"] - median_value)
                    for item in data
                )

                md_mean = md_mean_sum / n
                md_median = md_median_sum / n

                if "deviation" in calculations:
                    mean_work = "\n".join(
                        f"|{fmt(item['x'])} - {fmt(mean)}| × {item['f']} "
                        f"= {fmt(abs(item['x'] - mean) * item['f'])}"
                        for item in data
                    )

                    median_work = "\n".join(
                        f"|{fmt(item['x'])} - {fmt(median_value)}| × {item['f']} "
                        f"= {fmt(abs(item['x'] - median_value) * item['f'])}"
                        for item in data
                    )

                    results["Mean Deviation (Mean)"] = fmt(md_mean)
                    results["Mean Deviation (Median)"] = fmt(md_median)

                    calculation_steps.append({
                        "title": "Mean Deviation",
                        "formula": "MD = Σf|x - A| / Σf",
                        "working": (
                            "Mean Deviation about Mean\n"
                            f"{mean_work}\n"
                            f"Σf|x - Mean| = {fmt(md_mean_sum)}\n"
                            f"MD = {fmt(md_mean_sum)} / {n}\n"
                            f"MD = {fmt(md_mean)}\n\n"
                            "Mean Deviation about Median\n"
                            f"{median_work}\n"
                            f"Σf|x - Median| = {fmt(md_median_sum)}\n"
                            f"MD = {fmt(md_median_sum)} / {n}\n"
                            f"MD = {fmt(md_median)}"
                        )
                    })

                if "coefficient" in calculations:
                    coeff_mean = md_mean / abs(mean) if mean != 0 else None
                    coeff_median = (
                        md_median / abs(median_value)
                        if median_value != 0 else None
                    )

                    results["Coefficient of MD (Mean)"] = (
                        fmt(coeff_mean) if coeff_mean is not None
                        else "Undefined (Mean is zero)"
                    )

                    results["Coefficient of MD (Median)"] = (
                        fmt(coeff_median) if coeff_median is not None
                        else "Undefined (Median is zero)"
                    )

                    calculation_steps.append({
                        "title": "Coefficient of Mean Deviation",
                        "formula": "Coefficient = Mean Deviation / Central Value",
                        "working": (
                            f"About Mean = {fmt(md_mean)} / {fmt(mean)}\n"
                            f"= {results['Coefficient of MD (Mean)']}\n\n"
                            f"About Median = {fmt(md_median)} / {fmt(median_value)}\n"
                            f"= {results['Coefficient of MD (Median)']}"
                        )
                    })

            # Pass the calculated answers, explanation steps, and frequency table to the page.
            return render_template(
                "grouped.html",
                results=results,
                calculation_steps=calculation_steps,
                grouped_table=grouped_table,
                total_f=total_f,
                total_fx=fmt(total_fx)
            )

        except (ValueError, TypeError, ZeroDivisionError) as e:
            return render_template("grouped.html", error=str(e))

    return render_template("grouped.html")

# Start the Flask development server only when this file is run directly.
# debug=True reloads the server after code changes and displays helpful error details.
if __name__ == "__main__":
    app.run(debug=True)
