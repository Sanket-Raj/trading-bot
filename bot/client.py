import hashlib
import hmac
import time
from typing import Any, Optional
from urllib.parse import urlencode

import httpx

from .logging_config import setup_logger

logger = setup_logger("trading_bot.client")

BASE_URL = "https://testnet.binancefuture.com"


class BinanceAPIError(Exception):
    """Raised when the Binance API returns an error response."""
    def __init__(self, code: int, message: str):
        self.code = code
        self.message = message
        super().__init__(f"Binance API Error {code}: {message}")


class BinanceFuturesClient:
    def __init__(self, api_key: str, secret_key: str):
        if not api_key or not secret_key:
            raise ValueError("API key and secret key must not be empty.")
        self._api_key = api_key
        self._secret_key = secret_key
        self._client = httpx.Client(
            base_url=BASE_URL,
            timeout=10.0,
            headers={
                "X-MBX-APIKEY": self._api_key,
                "Content-Type": "application/x-www-form-urlencoded",
            },
        )

    def _sign(self, params: dict) -> dict:
        """Add timestamp and HMAC-SHA256 signature to params."""
        params["timestamp"] = int(time.time() * 1000)
        query_string = urlencode(params)
        signature = hmac.new(
            self._secret_key.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    def _signed_request(
        self, method: str, endpoint: str, params: Optional[dict] = None
    ) -> dict:
        """Send a signed request to Binance and return the JSON response."""
        params = params or {}
        signed_params = self._sign(params)

        # Log the request (redact the API key for security)
        log_params = {k: v for k, v in signed_params.items() if k != "signature"}
        logger.debug(
            "REQUEST | method=%s endpoint=%s headers={'X-MBX-APIKEY': '***REDACTED***'} params=%s",
            method,
            endpoint,
            log_params,
        )

        try:
            if method.upper() == "POST":
                response = self._client.post(endpoint, data=signed_params)
            elif method.upper() == "GET":
                response = self._client.get(endpoint, params=signed_params)
            elif method.upper() == "DELETE":
                response = self._client.delete(endpoint, params=signed_params)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")

            logger.debug(
                "RESPONSE | status=%s body=%s",
                response.status_code,
                response.text,
            )

            data: dict = response.json()

            # Binance error format: {"code": -XXXX, "msg": "..."}
            if "code" in data and data["code"] != 200:
                error_code = data.get("code", -1)
                error_msg = data.get("msg", "Unknown error")
                logger.error(
                    "BINANCE_API_ERROR | code=%s msg=%s", error_code, error_msg
                )
                raise BinanceAPIError(error_code, error_msg)

            return data

        except httpx.TimeoutException as exc:
            logger.error("NETWORK_ERROR | timeout | %s", str(exc))
            raise ConnectionError("Request timed out. Check your network connection.") from exc

        except httpx.RequestError as exc:
            logger.error("NETWORK_ERROR | %s", str(exc))
            raise ConnectionError(f"Network error: {exc}") from exc

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None,
        time_in_force: str = "GTC",
    ) -> dict[str, Any]:
        """Place an order on Binance Futures Testnet."""
        params: dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = time_in_force

        if order_type == "STOP_LIMIT":
            params["type"] = "STOP"
            params["price"] = price
            params["stopPrice"] = stop_price
            params["timeInForce"] = time_in_force

        return self._signed_request("POST", "/fapi/v1/order", params)

    def close(self):
        self._client.close()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()