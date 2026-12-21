import geopandas as gpd
import os
import rasterio
from rasterio.transform import from_origin
from rasterio.features import rasterize
from shapely.validation import explain_validity


in_path="data/raw/victoria_boundaries/STE_2021_AUST_SHP_GDA2020.zip"
out_path="data/processed/l6_vic_mask.tif"

left=-58000
top=6223750
pixel_size=250
n_rows=2234
n_cols=3285

australia_boundaries = gpd.read_file(in_path)
is_victoria=australia_boundaries["STE_NAME21"]=="Victoria"
l6_vic_polygon=australia_boundaries[is_victoria]
print(len(l6_vic_polygon))
print(l6_vic_polygon.crs)   
print(l6_vic_polygon.total_bounds)

print(l6_vic_polygon.crs)
l6_vic_polygon = l6_vic_polygon.to_crs(7855)
print(l6_vic_polygon.crs)



print(l6_vic_polygon.is_valid.tolist())
print(l6_vic_polygon.geom_type.tolist())
print(explain_validity(l6_vic_polygon.geometry.iloc[0]))
l6_vic_polygon.geometry = l6_vic_polygon.geometry.make_valid()
print(l6_vic_polygon.is_valid.tolist())
print(l6_vic_polygon.geom_type.tolist())
print(explain_validity(l6_vic_polygon.geometry.iloc[0]))

transform = from_origin(left, top, pixel_size, pixel_size)
l6_vic_mask = rasterize(
    l6_vic_polygon.geometry,
    out_shape=(n_rows, n_cols),
    transform=transform,
    fill=0,
    default_value=1,
    dtype="uint8",
)
print(l6_vic_mask.shape, l6_vic_mask.min(), l6_vic_mask.max(), l6_vic_mask.sum())
print(l6_vic_polygon.area.sum() / 1_000_000)

os.makedirs("data/processed", exist_ok=True)

with rasterio.open(
    out_path, "w" ,
    driver="GTiff",
    height=l6_vic_mask.shape[0],
    width=l6_vic_mask.shape[1],
    count=1,
    dtype="uint8",
    crs=l6_vic_polygon.crs,
    transform=transform,
    compress="lzw",
) as dst:
    dst.write(l6_vic_mask, 1)

with rasterio.open(out_path) as src:
    check = src.read(1)
print(check.sum())