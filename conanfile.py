from conan import ConanFile


class GdalAsyncDependencies(ConanFile):
    """
    Dependency manifest for the gdal-node native addon.

    This replaces the vendored sources under deps/, which used to be downloaded
    by deps/*.sh and then converted to gyp by hand. GDAL brings in the rest of
    the graph (proj, geos, hdf5, netcdf, curl, expat, sqlite3, openjpeg, libaec
    ...) through its own recipe, so only the top-level library is listed.

    Usage:

        conan install . -of build-conan -s build_type=Release
        conan build   . -of build-conan          # or the cmake-js preset

    The CMake side picks the package up through find_package(gdal CONFIG), which
    is what the CMakeDeps generator provides.

    GDAL comes from conan/recipes/gdal, the fork of the recipe of conan-center
    that carries the ExprTk and muparser options of the addon.
    """

    settings = "os", "arch", "compiler", "build_type"

    generators = "CMakeToolchain", "CMakeDeps"

    def requirements(self):
        # The version the addon is developed and tested against - it is also the
        # version of the vendored sources that used to live under deps/libgdal.
        # A version range is not an option: Conan resolves it to the newest
        # recipe it knows, which may not have a binary for the current
        # toolchain. Edit this line when the toolchain cannot consume it.
        # The set of drivers the addon ships is defined by conan/recipes/gdal,
        # a fork of the recipe of conan-center: it adds the ExprTk and muparser
        # options (VRT pixel functions, gdal.calcAsync/gdal.wrapVRT) and aligns
        # the defaults with the libraries that the addon used to vendor.  Keep
        # the configuration there and not here: the option names of the recipe
        # of conan-center change between its revisions.
        self.requires("gdal/3.13.0")
        # Transitive, and overridden here rather than in the fork because the
        # fork tracks conan-center, which pins proj/9.3.1: that one uses
        # uint8_t in src/apps/cct.cpp and src/apps/cs2cs.cpp without including
        # <cstdint>, which gcc 15 no longer accepts
        # (https://github.com/OSGeo/PROJ/issues/4215).  It compiles from source
        # in the Debug builds - conan-center only publishes Release binaries -
        # so any Linux image with a recent compiler trips over it.  Fixed
        # upstream in 9.5.0; GDAL only requires PROJ >= 6.3.
        #
        # 9.5.0 and not the newest: the addon ships the proj.db of deps/ as its
        # PROJ data (lib/gdal.js points gdal.setPROJSearchPath at it), and PROJ
        # refuses a database whose DATABASE.LAYOUT.VERSION.MINOR is older than
        # the one it was built with.  That proj.db is layout 1.4, which is what
        # 9.5.0 requires; 9.6.0 wants 1.5 and 9.7.0 wants 1.6, and both fail at
        # runtime with "It comes from another PROJ installation".  Bumping this
        # line past 9.5.0 means regenerating deps/libproj/proj/data/proj.db too.
        self.requires("proj/9.5.0", override=True)
