from prefect import flow, task
from pipeline import extract_data, transform_data, load_data, send_price_alert, plot_price_trends

@task
def task_extract():
    return extract_data()

@task
def task_transform(data):
    return transform_data(data)

@task
def task_load(df):
    load_data(df)

@task
def task_alert(df):
    send_price_alert(df)

@task
def task_plot():
    plot_price_trends()

@flow(name="Crypto Price ETL with Alerts")
def crypto_flow():
    raw = task_extract()
    clean = task_transform(raw)
    task_load(clean)
    task_alert(clean)
    task_plot()

if __name__ == "__main__":
    crypto_flow()
    print("Prefect flow executed successfully!")

