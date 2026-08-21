class AppUser {
  final int id;
  final String username;
  final String email;
  final String createdAt;

  AppUser({required this.id, required this.username, required this.email, required this.createdAt});

  factory AppUser.fromJson(Map<String, dynamic> json) => AppUser(
        id: json['id'],
        username: json['username'],
        email: json['email'],
        createdAt: json['created_at'],
      );
}

class RepoInfo {
  final String repoId;
  final String repoName;
  final int fileCount;
  final int chunkCount;

  RepoInfo({required this.repoId, required this.repoName, required this.fileCount, required this.chunkCount});

  factory RepoInfo.fromJson(Map<String, dynamic> json) => RepoInfo(
        repoId: json['repo_id'],
        repoName: json['repo_name'],
        fileCount: json['file_count'],
        chunkCount: json['chunk_count'],
      );
}

class ChatMatch {
  final String snippet;
  final String filePath;
  final String fileName;
  final int startLine;
  final int endLine;
  final double similarity;

  ChatMatch({
    required this.snippet,
    required this.filePath,
    required this.fileName,
    required this.startLine,
    required this.endLine,
    required this.similarity,
  });

  factory ChatMatch.fromJson(Map<String, dynamic> json) => ChatMatch(
        snippet: json['snippet'],
        filePath: json['file_path'],
        fileName: json['file_name'],
        startLine: json['start_line'],
        endLine: json['end_line'],
        similarity: (json['similarity'] as num).toDouble(),
      );
}

class PredictionResult {
  final bool confident;
  final String message;
  final String? predictedCategory;
  final double? confidence;
  final String? possibleCause;
  final String? suggestedFix;
  final List<dynamic>? topCandidates;
  final String? note;

  PredictionResult({
    required this.confident,
    required this.message,
    this.predictedCategory,
    this.confidence,
    this.possibleCause,
    this.suggestedFix,
    this.topCandidates,
    this.note,
  });

  factory PredictionResult.fromJson(Map<String, dynamic> json) => PredictionResult(
        confident: json['confident'],
        message: json['message'],
        predictedCategory: json['predicted_category'],
        confidence: (json['confidence'] as num?)?.toDouble(),
        possibleCause: json['possible_cause'],
        suggestedFix: json['suggested_fix'],
        topCandidates: json['top_candidates'],
        note: json['note'],
      );
}

class CategoryCount {
  final String category;
  final int count;

  CategoryCount({required this.category, required this.count});

  factory CategoryCount.fromJson(Map<String, dynamic> json) =>
      CategoryCount(category: json['category'] ?? 'Unknown', count: json['count'] ?? 0);
}

class ActivityDay {
  final String day;
  final int count;

  ActivityDay({required this.day, required this.count});

  factory ActivityDay.fromJson(Map<String, dynamic> json) =>
      ActivityDay(day: json['day'] ?? '', count: json['count'] ?? 0);
}

class DashboardStats {
  final int repositoriesAnalyzed;
  final int questionsAsked;
  final int errorsClassified;
  final List<dynamic> recentActivity;
  final List<CategoryCount> categoryBreakdown;
  final List<ActivityDay> activityTimeline;

  DashboardStats({
    required this.repositoriesAnalyzed,
    required this.questionsAsked,
    required this.errorsClassified,
    required this.recentActivity,
    this.categoryBreakdown = const [],
    this.activityTimeline = const [],
  });

  factory DashboardStats.fromJson(Map<String, dynamic> json) => DashboardStats(
        repositoriesAnalyzed: json['repositories_analyzed'],
        questionsAsked: json['questions_asked'],
        errorsClassified: json['errors_classified'],
        recentActivity: json['recent_activity'] ?? [],
        categoryBreakdown: ((json['category_breakdown'] as List?) ?? [])
            .map((e) => CategoryCount.fromJson(e))
            .toList(),
        activityTimeline:
            ((json['activity_timeline'] as List?) ?? []).map((e) => ActivityDay.fromJson(e)).toList(),
      );
}
