from locust import HttpUser, LoadTestShape, between, task


class ShopUser(HttpUser):
    wait_time = between(1, 3)

    @task(3)
    def list_products(self):
        self.client.get("/products")

    @task(2)
    def get_product(self):
        self.client.get("/products/1")

    @task(2)
    def list_categories(self):
        self.client.get("/categories")

    @task(1)
    def get_category(self):
        self.client.get("/categories/2")

    @task(1)
    def list_orders(self):
        self.client.get("/orders?user_id=1", name="/orders")


class StepLoad(LoadTestShape):
    def tick(self):
        run_time = self.get_run_time()
        if run_time >= 240:
            return None
        users = 50 * (int(run_time // 60) + 1)
        return users, 10