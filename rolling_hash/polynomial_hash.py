#!/usr/bin/env python
from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass
from typing import ClassVar, Final, final
from unittest import TestCase, main

from sympy import primitive_root

from modulus import Modulus
from primitive_root import primitive_roots_sorted

__all__: list[str] = [
    "Finalizer",
    "PolynomialHash",
]


@final
@dataclass(frozen=True, kw_only=True, slots=True)
class Finalizer:
    degree: ClassVar[Final[int]] = 3

    multiplier: Final[int]
    increment: Final[int]
    modulus: Final[Modulus]

    @final
    def __call__(
        self,
        state: int,
        length: int,
        /,
        polynomial_hash: PolynomialHash,
    ) -> int:
        remainder: int = state % self.modulus
        result: int = (
            pow(state, Finalizer.degree, mod=polynomial_hash.modulus.modulus)
            * polynomial_hash.multiplier + length + polynomial_hash.increment
        ) % polynomial_hash.modulus
        result = (
            pow(result, Finalizer.degree, mod=polynomial_hash.modulus.modulus)
            * self.multiplier + self.increment
        ) % self.modulus
        div, mod = divmod(result << self.modulus.bits, self.modulus.modulus)
        return div + (mod > remainder)


@final
@dataclass(frozen=True, kw_only=True, slots=True)
class PolynomialHash:
    multiplier: Final[int]
    increment: Final[int]
    modulus: Final[Modulus]
    seed: Final[int]
    finalizer: Final[Callable[[int, int, PolynomialHash], int]]

    @final
    def __call__(self, binary: bytes, /) -> int:
        state: int = self.seed
        for byte in binary:
            state = (
                state * self.multiplier + byte + self.increment
            ) % self.modulus

        return self.finalizer(state, len(binary), self)


@final
class TestFinalizer(TestCase):
    @final
    @staticmethod
    def finalizer(
        finalizer: Finalizer,
        state: int,
        length: int,
        /,
        polynomial_hash: PolynomialHash,
    ) -> int:
        degree: int = finalizer.degree
        multiplier: int = finalizer.multiplier
        increment: int = finalizer.increment
        modulus: int = finalizer.modulus

        remainder: int = state % modulus
        result: int = (
            pow(state, degree, mod=polynomial_hash.modulus.modulus)
            * polynomial_hash.multiplier + length + polynomial_hash.increment
        ) % polynomial_hash.modulus
        result = (
            pow(result, degree, mod=polynomial_hash.modulus.modulus)
            * multiplier + increment
        ) % modulus
        div, mod = divmod(result << modulus.bits, modulus.modulus)
        return div + (mod > remainder)

    @final
    def test_call(self):
        for finalizer_modulus in [
            Modulus(bits=32, offset=-5),
            Modulus(bits=32, offset=61),
        ]:
            finalizer: Finalizer = Finalizer(
                multiplier=primitive_root(finalizer_modulus.modulus),
                increment=1,
                modulus=finalizer_modulus,
            )
            for modulus in [
                Modulus(bits=64, offset=-1469),
                Modulus(bits=64, offset=3103),
            ]:
                polynomial_hash: PolynomialHash = PolynomialHash(
                    multiplier=next(filter(
                        lambda root: root >= 256,
                        primitive_roots_sorted(finalizer_modulus.modulus),
                    )),
                    increment=1,
                    modulus=modulus,
                    seed=1,
                    finalizer=finalizer,
                )
                for state in [
                    0, 1, 2, 3, 4, 5, 6, 7,
                    finalizer_modulus.modulus - 4, finalizer_modulus.modulus - 3,
                    finalizer_modulus.modulus - 2, finalizer_modulus.modulus - 1,
                    finalizer_modulus.modulus, finalizer_modulus.modulus + 1,
                    finalizer_modulus.modulus + 2, finalizer_modulus.modulus + 3,
                    modulus.modulus - 4, modulus.modulus - 3,
                    modulus.modulus - 2, modulus.modulus - 1,
                    modulus.modulus, modulus.modulus + 1,
                    modulus.modulus + 2, modulus.modulus + 3,
                ]:
                    for length in range(8):
                        self.assertEqual(
                            finalizer(state, length, polynomial_hash),
                            self.finalizer(finalizer, state, length, polynomial_hash),
                        )


@final
class TestPolynomialHash(TestCase):
    @final
    @staticmethod
    def polynomial_hash(poly_hash: PolynomialHash, binary: bytes) -> int:
        multiplier: int = poly_hash.multiplier
        increment: int = poly_hash.increment
        modulus: int = poly_hash.modulus

        result: int = poly_hash.seed
        for byte in binary:
            result = (result * multiplier + byte + increment) % modulus
        return poly_hash.finalizer(result, len(binary), poly_hash)

    @final
    def test_call(self):
        for modulus in [
            Modulus(bits=64, offset=-1469),
            Modulus(bits=64, offset=3103),
        ]:
            for finalizer_modulus in [
                Modulus(bits=32, offset=-5),
                Modulus(bits=32, offset=61),
            ]:
                finalizer: Finalizer = Finalizer(
                    multiplier=primitive_root(finalizer_modulus.modulus),
                    increment=1,
                    modulus=finalizer_modulus,
                )
                poly_hash: PolynomialHash = PolynomialHash(
                    multiplier=next(filter(
                        lambda root: root >= 256,
                        primitive_roots_sorted(finalizer_modulus.modulus),
                    )),
                    increment=1,
                    modulus=modulus,
                    seed=1,
                    finalizer=finalizer,
                )
                for binary in [
                    B"", B"\x00", B"\x01", B"\xFF",
                    B"\x00\x00", B"\x00\x01", B"\x00\xFF",
                    B"\x01\x00", B"\x01\x01", B"\x01\xFF",
                    B"\xFF\x00", B"\xFF\x01", B"\xFF\xFF",
                    B"\x00\x00\x00", B"\x00\x00\x01", B"\x00\x00\xFF",
                    B"\x00\x01\x00", B"\x00\x01\x01", B"\x00\x01\xFF",
                    B"\x00\xFF\x00", B"\x00\xFF\x01", B"\x00\xFF\xFF",
                    B"\x01\x00\x00", B"\x01\x00\x01", B"\x01\x00\xFF",
                    B"\x01\x01\x00", B"\x01\x01\x01", B"\x01\x01\xFF",
                    B"\x01\xFF\x00", B"\x01\xFF\x01", B"\x01\xFF\xFF",
                    B"\xFF\x00\x00", B"\xFF\x00\x01", B"\xFF\x00\xFF",
                    B"\xFF\x01\x00", B"\xFF\x01\x01", B"\xFF\x01\xFF",
                    B"\xFF\xFF\x00", B"\xFF\xFF\x01", B"\xFF\xFF\xFF",
                    B"\x00\x00\x00\x00",
                ]:
                    self.assertEqual(
                        poly_hash(binary),
                        self.polynomial_hash(poly_hash, binary),
                    )


if __name__ == "__main__":
    main()
