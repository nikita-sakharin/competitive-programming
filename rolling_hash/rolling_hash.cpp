namespace {
    template<integral T>
    constexpr auto
        width{numeric_limits<T>::is_signed + numeric_limits<T>::digits};

    template<signed_integral T>
    constexpr T multiplyHigh(const T x, const T y) noexcept {
        using Unsigned = make_unsigned_t<T>;

        static constexpr auto shift{width<T> >> 1},
            mask{(T{1} << shift) - T{1}};

        const auto
            xHigh{T(Unsigned(x) >> shift)}, xLow{x & mask},
            yHigh{T(Unsigned(y) >> shift)}, yLow{y & mask};

        T z2 = xLow * yLow;
        T t = xHigh * yLow + (z2 >>> shift);
        T z1{t & mask};
        T z0{t >> shift};
        z1 += xLow * yHigh;

        return xHigh * yHigh + z0 + (z1 >> 32);
    }
}

int main() {
    return 0;
}
