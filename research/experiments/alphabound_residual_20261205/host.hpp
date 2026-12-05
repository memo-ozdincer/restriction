// Unit-cost row additions from identity to m. Six-bit row packing.
template<int N> int host_direction(Map m) {
    int rows[N], delta[N], changed = 0;
    Map endpoints = 0;
    for (int i = 0; i < N; ++i) {
        rows[i] = (m >> (6*i)) & 63;
        delta[i] = rows[i] ^ (1 << i);
        changed += delta[i] != 0;
        endpoints |= (Map(1) << rows[i]) | (Map(1) << (1 << i));
    }
    Map missing = 0;
    for (int i = 0; i < N; ++i)
        if (delta[i] && !(endpoints & (Map(1) << delta[i])))
            missing |= Map(1) << delta[i];
    if (!missing) return changed;
    // At most one extra write: exactly one changed row is written twice.
    for (int i = 0; i < N; ++i) {
        if (!delta[i]) continue;
        Map others = 0, required = 0;
        for (int j = 0; j < N; ++j) if (j != i) {
            others |= (Map(1) << rows[j]) | (Map(1) << (1 << j));
            if (delta[j]) required |= Map(1) << delta[j];
        }
        required &= ~endpoints;
        if (required & (required-1)) continue;
        // First and second controls both come from other rows' endpoints.
        for (Map bits = others; bits; bits &= bits-1) {
            int temp = (1 << i) ^ __builtin_ctzll(bits);
            if (temp && (others & (Map(1) << (temp ^ rows[i]))) &&
                (!required || required == (Map(1) << temp))) return changed+1;
        }
    }
    return changed+2;
}
