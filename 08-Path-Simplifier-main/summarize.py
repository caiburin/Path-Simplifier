"""Summarize a path in a map, using the standard Ramer-Douglas-Peucher (aka Duda-Hart)
split-and-merge algorithm.
Author: Cai Burin
Credits: TBD
"""

import csv
import doctest

import geometry
import map_view
import config

import logging
logging.basicConfig()
log = logging.getLogger(__name__)
log.setLevel(logging.INFO)


def read_points(path: str) -> list[tuple[float, float]]:
    """ Function that reads points wrtten in Easting and Northing 
        from a CSV file returns a list containing the points.
        """
    points_list = []
    with open(path, newline="", encoding="utf-8-sig") as source_file:
        reader = csv.DictReader(source_file)
        for row in reader:
            easting = float(row['Easting'])
            northing = float(row['Northing'])
            points_list.append((easting, northing))
    return points_list


def summarize(points: list[tuple[float, float]],
              tolerance: int = config.TOLERANCE_METERS,
              ) -> list[tuple[float, float]]:
    """ Function that summarizes a path based on important points along
        the path within a given tollerence. 
    >>> path = [(0,0), (1,1), (2,2), (2,3), (2,4), (3,4), (4,4)]
    >>> expect = [(0,0), (2,2), (2,4), (4,4)]
    >>> simple = summarize(path, tolerance=0.5)
    >>> simple == expect
    True
    """
    summary: list[tuple[float, float]] = [points[0]]
    epsilon = float(tolerance * tolerance)

    def simplify(start: int, end: int):
        """Add necessary points in (start, end] to summary."""
        log.debug(f"Simplifying from {start}: {points[start]} to {end}: {points[end]}, {points[start+1:end]}")
        log.debug(f"Summary so far: {summary}")
        if end - start > 2:
            map_view.scratch(points[start], points[end])
        largest_dev = 0
        p = 0
        for point in points[start: end]:
            deviation = geometry.deviation_sq(points[start], points[end], point)
            if deviation > epsilon and deviation > largest_dev:
                largest_dev = deviation
                p = points.index(point)
        if p == 0: # Base Case
            summary.append(points[end])
            map_view.plot_to(points[end])
        else: # Recursive Cases
            simplify(start, p)
            simplify(p, end)

    simplify(0, len(points)-1)
    return summary


def main():
    points = read_points(config.UTM_CSV)
    map_view.init()
    print(f"{len(points)} raw points")
    summary = summarize(points, config.TOLERANCE_METERS)
    print(f"{len(summary)} points in summary")
    map_view.clean_scratches()
    #for point in points:
       # map_view.plot_to(point)
    map_view.wait_to_close()

if __name__ == "__main__":
    doctest.testmod()
    print("Tested")
    main()
