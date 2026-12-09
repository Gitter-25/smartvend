from vending_controller import VendingController


# Start the SmartVend RFID vending simulation.
def main():

    print("==============================")
    print("SMARTVEND RFID SIMULATION")
    print("==============================")

    # Initialize the vending controller.
    controller = VendingController()

    # Run continuous customer sessions.
    controller.run()


# Start when this file is executed.
if __name__ == "__main__":

    main()