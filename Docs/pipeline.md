## RULES (whole model)
grid:     reference = L6 grid | EPSG:7855 | 250 m | nodata -9999
classes:  np.digitize(v, breaks, right=False) → bins min ≤ v < max
masks:    1 = buildable, 0 = excluded
classes resample: nearest only (never average)

## L6 VICTORIA (first: defines the grid)
in:   data/raw/victoria_boundaries/STE_2021_AUST_SHP_GDA2020.zip
  1 to_crs     | gdf.to_crs(7855)
  2 make_valid | gdf.geometry = gdf.make_valid()
  3 rasterize  | rasterio.features.rasterize(shapes, out_shape, transform,
                 fill=0, default_value=1, dtype="uint8")
out:  data/processed/l6_vic_mask.tif   (1 Victoria, 0 outside)

## VECTOR PREP (L3, L4, L5, L7)
in:   data/raw/<layer>
  1 to_crs     | gdf.to_crs(7855)   (GDA94→GDA2020 chosen here; check
                 pyproj.TransformerGroup if needed)
  2 make_valid | gdf.make_valid()
  3 clip       | gpd.clip(gdf, vic_polygon_7855)
out:  data/interim/<layer>_7855_clip.gpkg

## L1 GHI
in:   data/raw/ghi.tif (EPSG:4326)
  1 warp       | rasterio.warp.reproject(..., dst_transform=ref,
                 dst_crs=7855, resampling=Resampling.bilinear)
  2 mask       | where l6 == 0 → nodata
  3 reclassify | np.digitize(..., ghi_breaks) → 1–5
out:  data/processed/l1_ghi_score_1to5.tif

## L2 SLOPE
in:   data/raw/DEM (VicGrid94, 10 m)
  1 warp       | reproject to ref grid, Resampling.average
                 (or bilinear; write down which and why)
  2 slope      | gdal.DEMProcessing(out, src, "slope", alg="Horn")
                 (DEM must be in metres)
  3 mask       | where l6 == 0 → nodata   (after slope, not before)
  4 reclassify | np.digitize(..., slope_breaks) → 1–5
out:  data/processed/l2_slope_score_1to5.tif

## L3 TRANSMISSION and L5 ROADS (distance layers)
in:   data/interim/l3_... .gpkg | l5: filter fclass first (gdf[gdf.fclass.isin(main_roads)])
  1 rasterize  | fill=0, default_value=1   (1 = line)
  2 invert     | target = (grid == 0)      (line becomes 0)
  3 distance   | scipy.ndimage.distance_transform_edt(target, sampling=250) → metres
  4 mask       | where l6 == 0 → nodata
  5 reclassify | np.digitize(..., grid_breaks / road_breaks) → 1–5
out:  data/processed/l3_transmission_score_1to5.tif
      data/processed/l5_road_score_1to5.tif

## L4 CAPAD (exclusion mask)
in:   data/interim/l4_capad_7855_clip.gpkg
  1 rasterize  | fill=1, default_value=0, all_touched=? (write your choice)
out:  data/processed/l4_capad_mask.tif

## L7 LAND USE
in:   data/interim/l7_landuse_7855_clip.gpkg
  urban:  filter codes → rasterize fill=1, default_value=0
          out: data/processed/l7_urban_mask.tif
  forest: filter codes → rasterize fill=1, default_value=0
          out: data/processed/l7_forest_mask.tif
  zones:  rasterize the code field (shapes=(geom, code)) → map code→score
          with a lookup dict (not digitize: codes are categories, not numbers)
          out: data/processed/l7_zone_score_1to5.tif

## FINAL SUITABILITY
in:   l1_ghi, l2_slope, l3_transmission, l5_road, l7_zone   (scores 1–5)
      l4_capad_mask, l7_urban_mask, l7_forest_mask         (1/0)
      l6_vic_mask                                          (1/0)
  0 check      | all inputs: same shape, transform, CRS (assert)
  1 weighted   | score = w1*ghi + w2*slope + w3*trans + w5*road + w7*zone
                 (weights from your v1 table, Σw = 1)
  2 exclusions | suit = score * capad * urban * forest
  3 outside    | where l6 == 0 → nodata (-9999)
  4 save       | float32, nodata=-9999, EPSG:7855
out:  data/processed/suitability_0to5.tif