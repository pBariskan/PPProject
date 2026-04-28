from storage import DataStore
from tracker import FitTracker
from ui import FitTrackApp


def main() -> None:
    store = DataStore()
    tracker = FitTracker(store)
    app = FitTrackApp(tracker)
    app.mainloop()


if __name__ == "__main__":
    main()
