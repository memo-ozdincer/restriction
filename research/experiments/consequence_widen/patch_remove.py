from surgery import jobs, launch

if __name__ == "__main__":
    for n, g, d in [(10, 29, 8), (12, 39, 9)]:
        launch(
            jobs(n, g, d, 1, ["fixed_arbitrary", "retime_arbitrary"]),
            f"arbitrary_surgery{n}",
            4,
        )
