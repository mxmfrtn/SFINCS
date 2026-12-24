/* Exercise the public C bindings against the same static library as sfincs. */
#undef NDEBUG
#include <assert.h>
#include <stdio.h>
#include <string.h>

extern int initialize(void), update_until(double), finalize(void);
extern int get_var_rank(const char *, int *), get_var_shape(const char *, int *);
extern int get_var_type(const char *, char *), get_value_ptr(const char *, void **);
extern int set_logical(const char *, int *), update_bed_level(void);

static void *variable(const char *name, const char *type, int count) {
    /* Keep the old six-integer write inside our buffer and detect it. */
    int guard[7] = {17, -1, 19, 23, 29, 31, 37};
    int rank = -1;
    char actual[64] = {0};
    void *ptr = guard;
    int status = type ? 0 : -1;

    assert(get_var_rank(name, &rank) == status && rank == (type ? 1 : 0));
    assert(get_var_shape(name, guard + 1) == status && guard[1] == count);
    assert(guard[0] == 17 && guard[2] == 19 && guard[3] == 23 &&
           guard[4] == 29 && guard[5] == 31 && guard[6] == 37);
    assert(get_var_type(name, actual) == status);
    assert(!type || strcmp(type, actual) == 0);
    assert(get_value_ptr(name, &ptr) == (count ? 0 : -1));
    assert(count ? ptr != NULL : ptr == NULL);
    return ptr;
}

extern int get_sfincs_cell_index(double *, double *, int *);
extern int get_sfincs_cell_indices(double *, double *, int *, int);

static void lookup(FILE *points) {
    double x[1024], y[1024];
    int expected[1024], indices[1024], single;
    int n = 0;
    while (n < 1024 && fscanf(points, "%lf%lf%d", &x[n], &y[n], &expected[n]) == 3) {
        ++n;
    }
    assert(n && feof(points));
    fclose(points);
    assert(get_sfincs_cell_indices(x, y, indices, n) == 0);
    for (int i = 0; i < n; ++i) {
        assert(get_sfincs_cell_index(&x[i], &y[i], &single) == 0);
        if (single != expected[i] || indices[i] != single) {
            fprintf(stderr, "(%g, %g) expected %d, scalar %d, bulk %d\n",
                    x[i], y[i], expected[i], single, indices[i]);
            assert(0);
        }
    }
    puts("BMI lookup passed");
}

int main(int argc, char **argv) {
    if (argc == 2 && !strcmp(argv[1], "--reject")) {
        assert(initialize() != 0);
        puts("BMI returned initialization error");
        return 0;
    }
    int enabled = 1;
    int shape[6] = {0};
    assert(initialize() == 0);
    FILE *points = fopen("lookup.txt", "r");
    if (points) {
        lookup(points);
        assert(update_until(8.0) == 0);
        assert(finalize() == 0);
        return 0;
    }
    assert(get_var_shape("zs", shape) == 0 && shape[0] > 0);
    int count = shape[0];
    variable("zs", "double", count);
    variable("z_index_z_n", "integer", count);
    variable("z_index_z_m", "integer", count);
    variable("missing", NULL, 0);
    variable("uorb", "float", 0);
    variable("dzbext", "float", 0);
    assert(set_logical("dzbext", &enabled) == 0);
    float *increment = variable("dzbext", "float", count);
    assert(update_until(2.0) == 0);
    for (int i = 0; i < count; ++i) {
        increment[i] = 0.125f;
    }
    assert(update_bed_level() == 0);
    assert(update_until(8.0) == 0);
    assert(finalize() == 0);
    puts("BMI checks passed");
    return 0;
}
