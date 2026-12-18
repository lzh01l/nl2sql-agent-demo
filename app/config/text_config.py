from dataclasses import dataclass
from pathlib import Path
from omegaconf import OmegaConf

from app.config.app_config import app_config


@dataclass
class Console:
    enable:bool
    level: str


@dataclass
class Product:
    product_name: str
    price: float
    category: str
    console: Console


# 配置文件路径
config_file=Path(__file__).parents[2]/ "conf"/"text_config.yaml"
# 读取配置文件
context=OmegaConf.load(config_file)
# 配置封装对象
schema = OmegaConf.structured(Product)
# 合并转成对象
product:Product=OmegaConf.to_object(OmegaConf.merge(context,schema))

print(product.product_name)
print(product.price)
print(product.category)

print(product.console.level)
print(product.console.enable)

print(app_config.logging.console.enable)
