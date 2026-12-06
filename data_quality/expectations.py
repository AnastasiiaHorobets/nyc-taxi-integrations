import great_expectations as gx

REQUIRED_COLUMNS = {
    "bronze": [
        "tpep_pickup_datetime",
        "tpep_dropoff_datetime",
        "PULocationID",
        "trip_distance",
        "fare_amount",
        "total_amount",
    ],
    "silver": [
        "pickup_datetime",
        "dropoff_datetime",
        "pickup_location_id",
        "trip_distance",
        "fare_amount",
        "total_amount",
    ],
}

POSITIVE_COLUMNS = ["trip_distance", "fare_amount"]

DATETIME_COLUMNS = {
    "bronze": {
        "pickup": "tpep_pickup_datetime",
        "dropoff": "tpep_dropoff_datetime",
    },
    "silver": {
        "pickup": "pickup_datetime",
        "dropoff": "dropoff_datetime",
    },
}


def completeness_checks(layer: str):
    rules = []

    for column in REQUIRED_COLUMNS[layer]:
        rule = gx.expectations.ExpectColumnValuesToNotBeNull(
            column=column,
        )

        rules.append(rule)

    return rules


def consistency_checks(layer: str):
    columns = DATETIME_COLUMNS[layer]

    return [
        gx.expectations.ExpectColumnPairValuesAToBeGreaterThanB(
            column_A=columns["dropoff"], column_B=columns["pickup"], or_equal=False
        )
    ]


def validity_checks():
    rules = []

    for column in POSITIVE_COLUMNS:
        rule = gx.expectations.ExpectColumnValuesToBeBetween(
            column=column,
            min_value=0,
            strict_min=True,
        )

        rules.append(rule)

    return rules


def distribution_checks():
    return [
        gx.expectations.ExpectColumnMeanToBeBetween(
            column="trip_distance",
            min_value=1,
            max_value=10,
        ),
        gx.expectations.ExpectColumnMedianToBeBetween(
            column="trip_distance",
            min_value=0.5,
            max_value=5,
        ),
        gx.expectations.ExpectColumnMeanToBeBetween(
            column="fare_amount",
            min_value=5,
            max_value=50,
        ),
        gx.expectations.ExpectColumnMedianToBeBetween(
            column="fare_amount",
            min_value=5,
            max_value=30,
        ),
    ]


def schema_checks(layer: str):
    return [
        gx.expectations.ExpectTableColumnsToMatchSet(
            column_set=REQUIRED_COLUMNS[layer],
            exact_match=False,
        )
    ]


def build_expectations(layer: str):
    rules = []

    rules.extend(schema_checks(layer))
    rules.extend(completeness_checks(layer))
    rules.extend(validity_checks())
    rules.extend(consistency_checks(layer))
    rules.extend(distribution_checks())

    return rules
