import 'package:flutter/material.dart';

/// Maps a file extension to a display icon/color/language label, so chat
/// results and history look like a real code tool instead of plain text.
class FileTypeStyle {
  final IconData icon;
  final Color color;
  final String label;
  const FileTypeStyle(this.icon, this.color, this.label);
}

FileTypeStyle fileTypeStyleFor(String fileName) {
  final ext = fileName.contains('.') ? fileName.split('.').last.toLowerCase() : '';
  return switch (ext) {
    'py' => const FileTypeStyle(Icons.code_rounded, Color(0xFF3776AB), 'Python'),
    'dart' => const FileTypeStyle(Icons.flutter_dash_rounded, Color(0xFF0175C2), 'Dart'),
    'js' || 'jsx' => const FileTypeStyle(Icons.javascript_rounded, Color(0xFFE0A800), 'JavaScript'),
    'ts' || 'tsx' => const FileTypeStyle(Icons.code_rounded, Color(0xFF3178C6), 'TypeScript'),
    'java' => const FileTypeStyle(Icons.coffee_rounded, Color(0xFFB07219), 'Java'),
    'kt' => const FileTypeStyle(Icons.code_rounded, Color(0xFF7F52FF), 'Kotlin'),
    'sql' => const FileTypeStyle(Icons.storage_rounded, Color(0xFF4479A1), 'SQL'),
    'json' => const FileTypeStyle(Icons.data_object_rounded, Color(0xFF888888), 'JSON'),
    'yaml' || 'yml' => const FileTypeStyle(Icons.settings_rounded, Color(0xFFCB171E), 'YAML'),
    'html' => const FileTypeStyle(Icons.html_rounded, Color(0xFFE34C26), 'HTML'),
    'css' => const FileTypeStyle(Icons.css_rounded, Color(0xFF264DE4), 'CSS'),
    'md' => const FileTypeStyle(Icons.description_rounded, Color(0xFF888888), 'Markdown'),
    _ => const FileTypeStyle(Icons.insert_drive_file_rounded, Color(0xFF888888), 'File'),
  };
}
