# Import every model so Base.metadata (used by Alembic autogenerate) sees them all.
from app.models.business import Business  # noqa: F401
from app.models.user import User  # noqa: F401
from app.models.refresh_token import RefreshToken  # noqa: F401
from app.models.vendor import Vendor  # noqa: F401
from app.models.product import Product  # noqa: F401
from app.models.inventory import Inventory  # noqa: F401
from app.models.order import Order  # noqa: F401
from app.models.packing_log import PackingLog  # noqa: F401
from app.models.scan_history import ScanHistory  # noqa: F401
from app.models.activity_log import ActivityLog  # noqa: F401
from app.models.setting import Setting  # noqa: F401
