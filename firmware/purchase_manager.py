import os
import time
import json
import binascii


# Manage RFID purchases and purchase recovery.
class PurchaseManager:

    def __init__(self, api):

        self.api = api
        self.filename = "pending_purchase.json"

        # Store the latest purchase rejection reason.
        self.last_error = None

    # Generate a unique UUID for each purchase.
    def create_request_id(self):

        data = bytearray(os.urandom(16))

        data[6] = (data[6] & 15) | 64
        data[8] = (data[8] & 63) | 128

        value = binascii.hexlify(data).decode()

        return "{}-{}-{}-{}-{}".format(
            value[0:8],
            value[8:12],
            value[12:16],
            value[16:20],
            value[20:32]
        )

    # Check if an unresolved purchase exists.
    def has_pending(self):

        return self.filename in os.listdir()

    # Save the request ID before sending authorization.
    def save_pending(self, request_id):

        with open(self.filename, "w") as file:

            json.dump({
                "requestId": request_id
            }, file)

        os.sync()

    # Read the saved purchase request.
    def load_pending(self):

        with open(self.filename, "r") as file:

            return json.load(file)["requestId"]

    # Remove the request after a confirmed outcome.
    def clear_pending(self):

        if self.has_pending():

            os.remove(self.filename)
            os.sync()

    # Check the purchase status.
    def wait_for_result(self, request_id):

        for attempt in range(10):

            try:

                result = self.api.status(request_id)

                if result["ok"]:

                    data = result["data"]
                    state = data.get("state")

                    print("Purchase status:", state)

                    if data.get("id") != request_id:

                        print("Unexpected purchase ID.")
                        return False

                    if state == "Completed":

                        self.clear_pending()
                        self.last_error = None

                        print("Purchase completed.")
                        print("Virtual dispensing successful.")

                        return True

                    if state == "Failed":

                        self.clear_pending()
                        self.last_error = "rejected"

                        print("Purchase failed.")

                        return False

                else:

                    print("Status unavailable:", result["status"])

            except Exception as error:

                print("Status check error:", error)

            time.sleep(2)

        print("Purchase outcome not confirmed.")
        print("Request retained:", request_id)

        return False

    # Recover an unresolved purchase before accepting another.
    def recover(self):

        if not self.has_pending():

            return True

        print("Recovering previous purchase...")

        request_id = self.load_pending()

        self.wait_for_result(request_id)

        return not self.has_pending()

    # Authorize a new RFID purchase.
    def purchase(self, uid, slot):

        # Clear the previous rejection reason.
        self.last_error = None

        if self.has_pending():

            print("Previous purchase unresolved.")

            return False

        request_id = self.create_request_id()

        # Save before communicating with the backend.
        self.save_pending(request_id)

        print("Purchase request:", request_id)
        print("Authorizing purchase...")

        try:

            result = self.api.authorize(
                request_id,
                slot,
                uid
            )

            if result["ok"]:

                print("Purchase authorized.")

            else:

                message = result["data"].get("error", "")

                print("Authorization response:", message)

                # Convert known backend errors into kiosk codes.
                rejected = {
                    "Card not enrolled": "card_not_registered",
                    "Card unavailable": "card_unavailable",
                    "Wallet unavailable": "wallet_unavailable",
                    "Slot is out of stock": "out_of_stock",
                    "Insufficient wallet balance": "insufficient_balance",
                    "Machine has an unresolved dispense": "machine_busy"
                }

                # Clear only confirmed purchase rejections.
                if (
                    result["status"] in (404, 409)
                    and message in rejected
                ):

                    self.last_error = rejected[message]

                    self.clear_pending()

                    print("Purchase rejected.")
                    print("Rejection code:", self.last_error)

                    return False

        except Exception as error:

            print("Authorization communication error:", error)

        # Check status even if the authorization response was lost.
        return self.wait_for_result(request_id)