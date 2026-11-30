#!/usr/bin/env python
from collections.abc import Callable
from dataclasses import dataclass
from itertools import chain
from typing import ClassVar, Final, final
from unittest import TestCase, main

from modulus import Modulus

__all__: list[str] = [
    "Finalizer",
    "PolynomialHash",
]


@final
@dataclass(frozen=True, kw_only=True, slots=True)
class Finalizer:
    degree: ClassVar[Final[int]] = 3

    multiplier: int
    increment: int
    modulus: Modulus

    @final
    def __call__(self, state: int, /, modulus: Modulus) -> int:
        remainder: int = state % self.modulus
        result: int = (
            pow(state, Finalizer.degree, mod=modulus.modulus)
            * self.multiplier + self.increment
        ) % self.modulus
        div, mod = divmod(result << self.modulus.bits, self.modulus.modulus)
        return div + (mod > remainder)


@final
@dataclass(frozen=True, kw_only=True, slots=True)
class PolynomialHash:
    multiplier: int
    increment: int
    modulus: Modulus
    seed: int
    finalizer: Callable[[int, Modulus], int]

    @final
    def __call__(self, binary: bytes, /) -> int:
        state: int = self.seed
        for byte in chain(binary, (len(binary),)):
            state = (
                state * self.multiplier + byte + self.increment
            ) % self.modulus

        return self.finalizer(state, self.modulus)


@final
class TestFinalizer(TestCase):
    @final
    @staticmethod
    def finalizer(finalizer: Finalizer, state: int, / modulus: Modulus) -> int:
        degree: int = finalizer.degree
        multiplier: int = finalizer.multiplier
        increment: int = finalizer.increment
        modulus: int = finalizer.modulus

        remainder: int = state % self.modulus
        result = (
            pow(state, degree, mod=modulus.modulus)
            * multiplier + increment
        ) % modulus
        return poly_hash.finalizer(result, modulus)

    @final
    def test_call(self):
        for modulus in [
            Modulus(bits=64, offset=-1469), Modulus(bits=64, offset=3103),
        ]:
            finalizer: Finalizer = Finalizer(
                multiplier=5,
                increment=1,
                modulus=Modulus(bits=32, offset=-209),
            )
            poly_hash: PolynomialHash = PolynomialHash(
                multiplier=257,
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
                    self.polynomial_hash(poly_hash, binary)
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
        for byte in chain(binary, (len(binary),)):
            result = (result * multiplier + byte + increment) % modulus
        return poly_hash.finalizer(result, modulus)

    @final
    def test_call(self):
        for modulus in [
            Modulus(bits=64, offset=-1469), Modulus(bits=64, offset=3103),
        ]:
            finalizer: Finalizer = Finalizer(
                multiplier=5,
                increment=1,
                modulus=Modulus(bits=32, offset=-209),
            )
            poly_hash: PolynomialHash = PolynomialHash(
                multiplier=257,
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
                    self.polynomial_hash(poly_hash, binary)
                )


if __name__ == "__main__":
    main()
