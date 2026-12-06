import great_expectations as gx

from config import DEFAULT_PERIOD
from data_loader import get_available_periods, load_dataset
from expectations import build_expectations


def prepare_dataset(layer: str, period: str):
    df = load_dataset(layer, period)

    if layer == "silver" and "fare_amount" in df.columns:
        df["fare_amount"] = df["fare_amount"].astype("float64")

    return df


def create_batch_definition(context, layer: str):
    data_source = context.data_sources.add_pandas(name="taxi_data_source")

    data_asset = data_source.add_dataframe_asset(name=f"{layer}_taxi")

    return data_asset.add_batch_definition_whole_dataframe(name="monthly_batch")


def create_expectation_suite(context, layer: str):
    suite = gx.ExpectationSuite(name=f"{layer}_taxi_suite")

    suite = context.suites.add(suite)

    for rule in build_expectations(layer):
        suite.add_expectation(rule)

    return suite


def create_validation_definition(context, layer, batch_definition, suite):
    definition = gx.ValidationDefinition(
        name=f"{layer}_validation",
        data=batch_definition,
        suite=suite,
    )

    return context.validation_definitions.add(definition)


def run_validation(layer: str, period: str = DEFAULT_PERIOD):
    df = prepare_dataset(layer, period)
    context = gx.get_context(mode="ephemeral")

    batch_definition = create_batch_definition(context, layer)
    suite = create_expectation_suite(context, layer)

    validation = create_validation_definition(context, layer, batch_definition, suite)

    return validation.run(batch_parameters={"dataframe": df})


def run_period_validation(layer: str) -> dict:
    periods = get_available_periods(layer)

    if not periods:
        raise ValueError(f"No available periods for {layer}")

    results = {}

    for period in periods:
        results[period] = run_validation(layer, period)

    return results
