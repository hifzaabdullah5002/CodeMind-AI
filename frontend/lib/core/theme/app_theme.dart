import 'package:flutter/material.dart';

/// Material 3 theme, light + dark, built around one seed color so both
/// modes stay visually consistent instead of being hand-tuned separately.
class AppTheme {
  static const Color _seed = Color(0xFF6C5CE7);

  static const _fontFamily = 'Segoe UI';

  static ThemeData _build(ColorScheme scheme) {
    final isDark = scheme.brightness == Brightness.dark;

    return ThemeData(
      useMaterial3: true,
      colorScheme: scheme,
      fontFamily: _fontFamily,
      scaffoldBackgroundColor: scheme.surface,
      splashFactory: InkSparkle.splashFactory,
      textTheme: const TextTheme(
        headlineMedium: TextStyle(fontWeight: FontWeight.w700, letterSpacing: -0.5),
        headlineSmall: TextStyle(fontWeight: FontWeight.w700, letterSpacing: -0.3),
        titleLarge: TextStyle(fontWeight: FontWeight.w700),
        titleMedium: TextStyle(fontWeight: FontWeight.w600),
        bodyMedium: TextStyle(height: 1.45),
      ),
      cardTheme: CardThemeData(
        elevation: 0,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(18),
          side: BorderSide(color: scheme.outlineVariant.withValues(alpha: isDark ? 0.3 : 0.6), width: 1),
        ),
        color: scheme.surfaceContainerLow,
        margin: EdgeInsets.zero,
      ),
      appBarTheme: AppBarTheme(
        backgroundColor: scheme.surface,
        elevation: 0,
        scrolledUnderElevation: 0.5,
        centerTitle: false,
        titleTextStyle: TextStyle(
          color: scheme.onSurface,
          fontSize: 22,
          fontWeight: FontWeight.w700,
          letterSpacing: -0.3,
        ),
      ),
      navigationBarTheme: NavigationBarThemeData(
        backgroundColor: scheme.surfaceContainer,
        elevation: 0,
        height: 68,
        indicatorColor: scheme.primaryContainer,
        labelTextStyle: WidgetStateProperty.resolveWith(
          (states) => TextStyle(
            fontSize: 11.5,
            fontWeight: states.contains(WidgetState.selected) ? FontWeight.w700 : FontWeight.w500,
          ),
        ),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: scheme.surfaceContainerHighest.withValues(alpha: isDark ? 0.5 : 0.7),
        border: OutlineInputBorder(borderRadius: BorderRadius.circular(14), borderSide: BorderSide.none),
        enabledBorder: OutlineInputBorder(borderRadius: BorderRadius.circular(14), borderSide: BorderSide.none),
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(14),
          borderSide: BorderSide(color: scheme.primary, width: 1.6),
        ),
        contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
      ),
      filledButtonTheme: FilledButtonThemeData(
        style: FilledButton.styleFrom(
          padding: const EdgeInsets.symmetric(horizontal: 22, vertical: 14),
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
          textStyle: const TextStyle(fontWeight: FontWeight.w600, fontSize: 15),
        ),
      ),
      chipTheme: ChipThemeData(
        backgroundColor: scheme.surfaceContainerHighest,
        side: BorderSide.none,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(20)),
      ),
      dividerTheme: DividerThemeData(color: scheme.outlineVariant.withValues(alpha: 0.5)),
    );
  }

  static ThemeData light() =>
      _build(ColorScheme.fromSeed(seedColor: _seed, brightness: Brightness.light));

  static ThemeData dark() =>
      _build(ColorScheme.fromSeed(seedColor: _seed, brightness: Brightness.dark));
}

/// Small shared gradient used for hero/header accents across screens, so
/// the "brand" feel is consistent instead of every screen picking its own.
class AppGradients {
  static LinearGradient primary(ColorScheme scheme) => LinearGradient(
        begin: Alignment.topLeft,
        end: Alignment.bottomRight,
        colors: [scheme.primary, scheme.tertiary],
      );
}

/// Shared per-category color/icon mapping for the classifier's 6 known
/// categories -- used by both the classifier result card and the
/// dashboard's category breakdown, so a category always looks the same
/// wherever it appears.
class CategoryStyles {
  static const colors = {
    'Flutter Error': Color(0xFF2EA9E8),
    'Python Error': Color(0xFFE0A800),
    'SQL Error': Color(0xFF4479A1),
    'Git Error': Color(0xFFF34F29),
    'Gradle Error': Color(0xFF3D7B85),
    'API Error': Color(0xFF6C5CE7),
  };

  static const icons = {
    'Flutter Error': Icons.flutter_dash_rounded,
    'Python Error': Icons.code_rounded,
    'SQL Error': Icons.storage_rounded,
    'Git Error': Icons.merge_type_rounded,
    'Gradle Error': Icons.build_circle_rounded,
    'API Error': Icons.cloud_rounded,
  };
}
