# 한국어 PR 예시

다음 예시는 구조와 문체를 보정하기 위한 가상 사례다. 실제 PR의 사실이나 검증 결과로 복사하지 않는다.

## 목차

- [Backend/API](#backendapi)
- [Frontend/Web](#frontendweb)
- [CI/CD/Jenkins](#cicdjenkins)
- [Infrastructure/IaC](#infrastructureiac)
- [Database/Migration](#databasemigration)
  - [기존 프로시저 원문과 부하 근거](#같은-변경을-원문-또는-부하-근거로-설명하는-경우)
- [Library/Dependency](#librarydependency)
- [Mixed/Security and Operations](#mixedsecurity-and-operations)

## Backend/API

선택 배송지가 없는 주문은 조회 시 `500`을 반환했다. 변경된 응답 매퍼는 배송지가 비어 있는 경우를 처리하고, PR에는 해당 주문의 회귀 테스트가 추가됐다. 단위 테스트와 API 통합 테스트가 통과했으며 통합 테스트에서 주문 상세 반환을 확인했다.

```markdown
Title: 선택 배송지가 없는 주문의 조회 오류 수정

## Summary

선택 배송지가 없는 주문을 조회해도 주문 상세를 반환하도록 응답 매퍼를 보완해 해당 주문의 `500` 오류 수정

## Changes

- 선택 배송지에 대한 null-safe 매핑 추가
- 배송지 없는 주문 응답 테스트 추가

## Validation

- 단위 테스트 통과
- API 통합 테스트에서 배송지 없는 주문의 상세 정보 반환 확인

## Impact

- 배송지 없는 주문을 조회하는 API 소비자의 오류 응답 제거
```

## Frontend/Web

검색 결과가 없을 때 필터를 초기화하는 동작, 결과 카드의 `:focus-visible` 스타일, 두 동작의 컴포넌트 테스트가 diff에 추가됐다. 컴포넌트 테스트는 실행했지만 명령과 결과는 기록되지 않았다. Chrome 수동 검증에서는 키보드 탐색과 필터 초기화를 확인했다. PR에는 빈 상태와 결과 카드의 키보드 포커스를 보여주는 이미지가 각각 첨부됐다.

```markdown
Title: 검색 결과의 빈 상태와 키보드 탐색 개선

## Summary

검색 결과가 없을 때 다음 행동을 안내하는 빈 상태 추가 및 키보드 사용자가 현재 결과 카드를 식별할 수 있도록 포커스 스타일 개선

## Changes

- 검색 결과가 없을 때 필터 초기화 동작 표시
- 결과 카드에 `:focus-visible` 스타일 적용
- 빈 상태와 키보드 탐색 컴포넌트 테스트 추가

## Validation

- 검색 결과 컴포넌트 테스트 실행, 결과 미제공
- Chrome에서 키보드 탐색과 필터 초기화 동작 확인

## Impact

- 검색 결과가 없는 사용자의 복구 경로 제공
- 키보드 탐색 시 포커스 가시성 개선

## Screenshots

- 검색 결과 빈 상태 이미지 첨부
- 결과 카드 키보드 포커스 이미지 첨부
```

## CI/CD/Jenkins

`Jenkinsfile`은 운영 배포를 릴리스 브랜치로 제한하고 배포를 건너뛸 때 로그를 남긴다. 배포 스크립트에는 필수 인자 검증이 추가됐다. 기록된 `shellcheck scripts/deploy.sh` 검사는 통과했다. Jenkins Replay에서 PR 빌드는 배포를 건너뛰었고 릴리스 빌드는 배포 단계에 진입했다. 공식 배포·롤백 절차는 제공되지 않았다.

```markdown
Title: 릴리스 브랜치로 운영 배포 단계 제한

## Summary

운영 배포 단계를 릴리스 브랜치로 제한하도록 Jenkins 조건 강화 및 pull request와 일반 브랜치 빌드의 운영 배포 스크립트 진입 차단

## Changes

- 운영 배포 stage에 릴리스 브랜치 조건 추가
- 배포 shell script의 필수 인자 검증 추가
- 조건 불충족 시 배포 stage를 건너뛰도록 로그 보완

## Validation

- `shellcheck scripts/deploy.sh` 통과
- Jenkins Replay에서 PR 빌드의 배포 생략 및 릴리스 빌드의 배포 단계 진입 확인

## Impact

- 운영 배포 trigger 범위를 릴리스 브랜치로 제한

## Deployment and Rollback

- 권장 배포: shared pipeline 반영 후 다음 릴리스 빌드에서 조건 동작 확인
- 권장 롤백: 문제가 발생하면 이전 pipeline revision 복원
- 제공된 근거에서 공식 배포·롤백 절차 미확인
```

## Infrastructure/IaC

Terraform diff는 애플리케이션 서브넷의 라우트 대상을 기존 공유 NAT gateway에서 새 전용 gateway로 바꾸고 gateway 상태와 오류율 모니터링을 추가한다. 기록된 `terraform fmt -check`와 `terraform validate`가 통과했고 staging 계획에서 gateway 생성과 라우트 교체를 확인했다. 운영에는 아직 적용하지 않았으며 공식 롤백 절차는 제공되지 않았다.

```markdown
Title: 애플리케이션 서브넷의 NAT gateway 구성 분리

## Summary

애플리케이션 서브넷의 외부 통신 경로를 전용 NAT gateway로 변경하고, 운영 적용 시 공유 gateway 장애의 영향 감소 예상

## Changes

- 애플리케이션 전용 NAT gateway와 route 추가
- 기존 공유 route 참조 제거
- gateway 상태와 오류율 모니터링 항목 추가

## Validation

- `terraform fmt -check` 및 `terraform validate` 통과
- staging `terraform plan`에서 리소스 추가와 route 교체 확인
- 운영 apply 미실행

## Impact

- 애플리케이션 서브넷의 outbound route 변경
- NAT gateway 리소스 추가에 따른 비용 증가 가능성

## Deployment and Rollback

- 권장 배포: gateway 생성 후 route를 전환하고 outbound 연결 확인
- 권장 롤백: 기존 공유 gateway route 복원 후 신규 gateway 제거
- 공식 롤백 절차 미확인
```

## Database/Migration

diff에는 nullable 컬럼 `orders.order_channel`, 신규 주문의 생성 경로 저장, 기존 주문의 배치 backfill이 포함됐다. 전환 설계는 컬럼 추가, 애플리케이션 배포, backfill에 이어 누락 값을 확인한 후 제약 조건을 검토하도록 정했다. migration test가 통과했고 staging에서 100,000건을 backfill한 뒤 건수 일치를 확인했다.

```markdown
Title: 주문 처리 채널 컬럼과 단계적 backfill 추가

## Summary

주문 생성 경로를 기록하고 기존 행은 backfill 전까지 채널 값을 비워 둘 수 있도록 nullable `order_channel` 컬럼 추가

## Changes

- `orders.order_channel` nullable 컬럼 추가
- 신규 주문의 처리 채널 저장
- 기존 주문을 위한 batch backfill 추가

## Validation

- migration test 통과
- staging에서 100,000건 backfill과 건수 일치 확인

## Impact

- `order_channel` 값 기록에 필요한 추가 저장 공간
- backfill 실행 중 DB 부하 증가 가능성

## Migration

- 1단계: nullable 컬럼 추가
- 2단계: 신규 값을 기록하는 애플리케이션 배포
- 3단계: 기존 데이터 backfill
- 4단계: 누락 값 확인 후 제약 조건 검토

## Deployment and Rollback

- 권장 확인: 배치 처리 건수와 backfill 대상으로 선정한 주문 건수 대조
- 권장 롤백: 애플리케이션의 신규 컬럼 사용 중단 후 backfill 작업 중지
```

### 같은 변경을 원문 또는 부하 근거로 설명하는 경우

가상 PR에서 예약 만료 잡이 `library.expire_holds`를 호출하기 시작한다. 기존 프로시저의 본문은 아래 두 문장이 전부다. 스테이징 실행 계획은 `ix_holds_state_expiry` 선택을 보여주며 운영 부하 측정값은 없다.

기존 본문과 각 동작을 요청받았을 때의 `Changes` 발췌

````markdown
- 예약 만료 잡에서 `library.expire_holds` 호출 시작
- 기존 프로시저 본문

  ```sql
  BEGIN
    UPDATE library.holds SET state = 'expired'
      WHERE state = 'waiting' AND expires_at < CURRENT_DATE;
    INSERT INTO library.expiry_runs (affected_rows) VALUES (ROW_COUNT());
  END
  ```

- `UPDATE`는 `expires_at`이 DB 세션의 오늘 0시보다 이른 대기 예약만 만료로 변경
- `INSERT`는 직전 상태 변경 건수를 실행 이력에 기록
````

부하 근거만 간략히 요청받았을 때의 `Validation` 발췌

```markdown
- 스테이징 실행 계획에서 `library.expire_holds`의 만료 대상 탐색에 `ix_holds_state_expiry` 사용 확인
- 운영 데이터에서 실행 시간과 잠금 대기 미측정
```

## Library/Dependency

`RetryPolicy` 설정 객체를 추가하고 기존 overload를 deprecated 처리했다. 호환 계층을 통해 기존 호출을 계속 지원한다. 소비자 예제와 API 문서는 새 호출 방식을 권장하며, API 문서에는 기존 overload의 제거 시점이 명시되지 않았다. 지원 JDK 버전의 호환성 검증은 통과했고 `./gradlew test`의 개별 결과는 제공되지 않았다.

```markdown
Title: HTTP client retry 설정 API 통합

## Summary

분산된 retry 인자를 `RetryPolicy` 설정 객체로 통합하고 기존 overload 호환성을 유지하면서 신규 소비자의 retry 설정 경로 정리

## Changes

- `RetryPolicy` 공개 설정 객체 추가
- 기존 retry overload를 deprecated 처리
- 기존 인자를 `RetryPolicy`로 변환하는 호환 계층 추가
- 소비자 예제와 API 문서 갱신
- 신규 코드는 `RetryPolicy` 사용 권장

## Validation

- 미확인: `./gradlew test` 결과
- 지원 JDK 버전의 compatibility matrix 통과

## Impact

- 호환 계층을 통한 기존 호출 지원
- API 문서에 deprecated overload 제거 시점 미기재
- 신규 API 사용 시 retry 설정 방식 변경
```

## Mixed/Security and Operations

보안 이슈 `SAFE-0000`과 연계 PR `example/service#100`에 연결된 웹 애플리케이션 변경이다. diff에서 LDAP를 SSO interceptor로 교체하고 callback에서 세션을 생성하며 logout 후 SSO로 다시 진입한다. 구조화된 파일 로그에 MDC 요청 정보를 추가하고 Kubernetes 볼륨 마운트와 pod별 로그 경로를 위한 런타임 옵션을 설정한다. 변경된 JSP 템플릿은 저장소에 포함된 jQuery와 jQuery UI를 불러온다. diff에는 두 라이브러리의 취약 버전 교체와 해당 JSP 템플릿의 출력 처리 수정이 포함됐다.

SSO 수동 검증에서는 최종 화면 도달을 기록했다. callback 처리, 새 세션 생성, 런타임 로그, UI 회귀, DAST 재검사의 개별 결과는 제공되지 않았다. 배포 절차서에는 이전 application artifact와 manifest를 복원하는 롤백 절차가 명시돼 있다.

```markdown
Title: SSO 전환과 운영 logging 및 browser dependency 보안 개선

## Summary

LDAP 인증을 SSO로 전환하고 pod별 구조화 로그에 요청 정보 추가, 취약한 브라우저 의존성 교체 및 이를 불러오는 JSP 템플릿의 출력 처리 수정

## Changes

### Authentication

- 미인증 요청을 SSO 인증 흐름으로 전환
- callback 응답으로 application session 생성
- logout 이후 SSO 재인증 경로 적용

### Logging and Platform

- application logging을 구조화된 file output으로 전환
- request context를 MDC에 주입
- manifest에 볼륨 마운트 추가 및 런타임 옵션에 pod별 로그 경로 설정

### Dependency Security

- 취약한 jQuery 및 jQuery UI 버전 교체
- 두 라이브러리를 불러오는 JSP 템플릿의 출력 처리 수정

## Validation

- Authentication — 수동: SSO 후 최종 화면 도달 확인(callback 처리와 새 세션 생성은 미검증)
- Logging and Platform — 미확인: pod file 생성과 rotation 결과
- Dependency Security — 미확인: UI regression과 DAST 재검사 결과

## Impact

- 사용자 인증 진입점과 session 생성 흐름 변경
- 운영 log 형식과 pod별 저장 경로 변경
- 공통 browser dependency 변경에 따른 기존 화면 영향 가능성

## Deployment and Rollback

- 권장 배포: manifest와 application artifact를 함께 배포한 후 SSO callback과 pod log 생성을 순서대로 확인
- 확인된 롤백 절차: 이전 application artifact와 manifest 복원

## Review Guide

1. Authentication — 인증 interceptor와 callback session 처리 검토
2. Logging and Platform — logging configuration과 request context 주입을 검토한 뒤 manifest의 volume과 runtime option 변경 확인
3. Dependency Security — hand-written JSP 변경 검토 후 vendored/minified dependency 확인

## Related Issues

- SAFE-0000
- Paired PR: `example/service#100`
```
