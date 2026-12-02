
import cv2
import numpy as np
import time

from skimage import exposure, segmentation, feature
from scipy import ndimage as ndi

BASELINE_MIN_AREA = 1
BASELINE_CONNECTIVITY = 8
MORPH_CONFIGS = {'No Morphology': ([], 0, False), 'Erosion 3x3': (['Erosion'], 3, False), 'Dilation 3x3': (['Dilation'], 3, False), 'Opening 3x3': (['Opening'], 3, False), 'Closing 3x3': (['Closing'], 3, False), 'Erosion 5x5': (['Erosion'], 5, False), 'Dilation 5x5': (['Dilation'], 5, False), 'Opening 5x5': (['Opening'], 5, False), 'Closing 5x5': (['Closing'], 5, False), 'Opening + Closing 3x3': (['Opening', 'Closing'], 3, False), 'Closing + Opening 3x3': (['Closing', 'Opening'], 3, False), 'Opening + Closing 3x3 + Watershed': (['Opening', 'Closing'], 3, True)}

def contrast_stretching(image):

    p_low, p_high = np.percentile(
        image, (1, 99)
    )

    if p_high <= p_low:
        return image.copy()

    stretched = exposure.rescale_intensity(
        image,
        in_range=(p_low, p_high),
        out_range=(0, 255)
    )

    return stretched.astype(np.uint8)


def apply_filter(image, method):

    if method == "No Filter":
        return image.copy()

    elif method == "Gaussian 3x3":
        return cv2.GaussianBlur(
            image, (3, 3), 0
        )

    elif method == "Gaussian 5x5":
        return cv2.GaussianBlur(
            image, (5, 5), 0
        )

    elif method == "Median 5x5":
        return cv2.medianBlur(image, 5)

    elif method == "Sharpening":

        kernel = np.array([
            [0, -1, 0],
            [-1, 5, -1],
            [0, -1, 0]
        ], dtype=np.float32)

        return cv2.filter2D(
            image, -1, kernel
        )

    else:
        raise ValueError("Bilinmeyen filtre")


def apply_segmentation(image, method):

    if method.startswith("Fixed Threshold"):

        T = int(method.split()[-1])

        threshold, binary = cv2.threshold(
            image,
            T,
            255,
            cv2.THRESH_BINARY
        )

    elif method == "Otsu":

        threshold, binary = cv2.threshold(
            image,
            0,
            255,
            cv2.THRESH_BINARY + cv2.THRESH_OTSU
        )

    elif method == "Adaptive Gaussian":

        binary = cv2.adaptiveThreshold(
            image,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            51,
            -5
        )

        threshold = None

    else:
        raise ValueError("Bilinmeyen segmentasyon yöntemi")

    return threshold, binary


def apply_morphology(binary, method):
    ops, k, use_watershed = MORPH_CONFIGS[method]
    mask = binary.copy()
    if ops:
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
        for op in ops:
            if op == "Erosion":
                mask = cv2.erode(mask, kernel, iterations=1)
            elif op == "Dilation":
                mask = cv2.dilate(mask, kernel, iterations=1)
            else:
                flag = cv2.MORPH_OPEN if op == "Opening" else cv2.MORPH_CLOSE
                mask = cv2.morphologyEx(mask, flag, kernel, iterations=1)
    _, components = cv2.connectedComponents(mask, connectivity=8)
    labels = components
    if use_watershed:
        distance = ndi.distance_transform_edt(mask > 0)
        peaks = feature.peak_local_max(distance, min_distance=10,
                                       threshold_abs=3, labels=components,
                                       exclude_border=False)
        markers = np.zeros(mask.shape, dtype=np.int32)
        for i, (y, x) in enumerate(peaks, 1):
            markers[y, x] = i
        # Her bağlı bölgede en az bir işaretçi: watershed yalnızca ayırmayı değiştirir.
        for label_id, obj in enumerate(ndi.find_objects(components), 1):
            if obj is None:
                continue
            region = components[obj] == label_id
            local_markers = markers[obj]
            if not np.any(local_markers[region]):
                y, x = np.unravel_index(np.argmax(np.where(region, distance[obj], -1)), region.shape)
                local_markers[y, x] = int(markers.max()) + 1
        labels = segmentation.watershed(-distance, markers, mask=mask > 0,
                                        connectivity=np.ones((3, 3), dtype=bool))
    count = int(np.count_nonzero(np.unique(labels)))
    return mask, labels, count


def morphology_pipeline(image, method):
    start = time.perf_counter()
    processed = apply_filter(contrast_stretching(image), "Median 5x5")
    threshold, binary = apply_segmentation(processed, "Otsu")
    mask, labels, count = apply_morphology(binary, method)
    return {"binary": binary, "mask": mask, "labels": labels, "count": count,
            "threshold": threshold, "time_ms": (time.perf_counter()-start)*1000}


def baseline_pipeline(image):

    start_time = time.perf_counter()

    # 1. Otsu eşikleme
    threshold, binary = cv2.threshold(
        image,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )

    # 2. Bağlı bileşen analizi
    num_labels, labels, stats, centroids = (
        cv2.connectedComponentsWithStats(
            binary,
            connectivity=BASELINE_CONNECTIVITY
        )
    )

    # 3. Minimum alan kontrolü
    valid_labels = [
        label
        for label in range(1, num_labels)
        if stats[label, cv2.CC_STAT_AREA] >= BASELINE_MIN_AREA
    ]

    # 4. Hücre sayısı
    count = len(valid_labels)

    # 5. İşlem süresi (milisaniye)
    elapsed_ms = (
        time.perf_counter() - start_time
    ) * 1000

    return {
        "count": count,
        "threshold": threshold,
        "binary": binary,
        "labels": labels,
        "stats": stats,
        "centroids": centroids,
        "valid_labels": valid_labels,
        "time_ms": elapsed_ms
    }



LOCKED_MORPHOLOGY = 'Dilation 5x5'

def final_pipeline(image):
    return morphology_pipeline(image, LOCKED_MORPHOLOGY)
