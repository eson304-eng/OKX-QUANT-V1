from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    watchlist: str = "BTC-USDT-SWAP,ETH-USDT-SWAP,SOL-USDT-SWAP"
    risk_pct: float = 0.5
    max_daily_loss_pct: float = 1.5
    max_consecutive_losses: int = 2
    paper_equity_usdt: float = 800.0
    scan_interval_seconds: int = 60
    database_path: str = "/app/data/okx_quant.db"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def instruments(self):
        return [x.strip() for x in self.watchlist.split(",") if x.strip()]

settings = Settings()
