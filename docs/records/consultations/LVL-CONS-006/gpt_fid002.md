Đánh giá tư vấn chi tiết LVL-FID-002 — Project + Class
LVL-FID-002_20261011_PROJECT_CLASS.md
Tôi sẽ đánh giá FID-002 theo đúng mục tiêu của LineVue_Label: khai báo dự án và lớp, cho từng lớp đi qua cold start độc lập, cho phép các lớp tham gia vòng gán nhãn ở thời điểm khác nhau, và ngăn dữ liệu giữa các dự án bị trộn lẫn. Tôi sẽ phân biệt rõ yêu cầu đã có trong tài liệu, giả định thiết kế của tác giả và đề xuất cần Andy quyết định — không tự coi các đề xuất mới là yêu cầu đã được duyệt.
1. Kết luận tổng thể

Hướng thiết kế đúng và phù hợp kiến trúc
FID-002 tách cấu hình dự án (project.yaml) khỏi sổ trạng thái lớp (classes_state.json), có cơ chế chuyển trạng thái, và xác định phạm vi cô lập dữ liệu. Đây là nền tảng tốt cho việc vận hành nhiều dự án khách hàng.




Chưa nên triển khai nguyên trạng
Có những điểm chưa khớp hoàn toàn với pipeline kiến trúc, đặc biệt là trạng thái lớp, bằng chứng chuyển trạng thái, xử lý đường dẫn an toàn và ý nghĩa của type, anchors, prompts.



Khuyến nghị của tôi: giữ FID-002 làm bản thiết kế cơ sở, nhưng cần chỉnh sửa trước khi code. FID đang ở v0.1 DRAFT, vì vậy đây là thời điểm thích hợp để làm rõ hợp đồng dữ liệu và hành vi hệ thống trước khi các FID khác phụ thuộc vào nó.

2. Những điểm nên giữ nguyên
Nội dung trong FID-002	Đánh giá
Một dự án tương ứng một khách hàng hoặc một bộ dữ liệu, không gộp dữ liệu	Giữ. Đây là ranh giới dữ liệu quan trọng.
Mỗi lớp có trạng thái riêng	Giữ. Lớp mới không được làm thay đổi trạng thái của lớp cũ.
Dùng project.yaml để khai báo dự án và lớp	Giữ. Cấu hình dễ đọc, dễ kiểm tra và phù hợp việc thêm lớp.
Dùng classes_state.json để lưu trạng thái	Có thể giữ cho Phase 1, nhưng cần cơ chế ghi an toàn và lịch sử chuyển trạng thái.
YES/NO do con người quyết định	Giữ. Công cụ cung cấp bằng chứng, không tự quyết định lớp đã đủ tốt.
Có test cô lập hai dự án giả	Giữ và mở rộng thành kiểm tra truy cập thực tế, không chỉ kiểm tra chuỗi đường dẫn.
FID-002 không tự triển khai VLM, SAM 3, CVAT hay Stage 1/2	Giữ. Phân chia phạm vi giữa các FID là hợp lý.
Các điểm này phù hợp với mục tiêu và phạm vi mà FID-002 tự xác định. LVL-FID-002_20261011_PROJECT_CLASS.md

3. Các vấn đề quan trọng cần sửa trước khi triển khai
P0 — Cần xử lý trước khi code
P0-1
Trạng thái lớp chưa mô tả đầy đủ điều kiện chuyển tiếp
FID-002 quy định chuỗi:
DEFINED → GOLD_READY → DRAFTED → SCORED → STAGE1_WITH_DRAFTS / STAGE1_FROM_SCRATCH → STAGE2
Nhưng hiện tại chỉ nêu rõ điều kiện cho GOLD_READY, SCORED và quyết định YES/NO. Điều kiện của DRAFTED và STAGE2 chưa được xác định. LVL-FID-002_20261011_PROJECT_CLASS.md

Rủi ro: một lớp có thể được chuyển sang trạng thái mới dù chưa có đủ dữ liệu hoặc bằng chứng tương ứng.



P0-2
GOLD_READY chỉ yêu cầu một nhãn là quá yếu
FID-002 quy định GOLD_READY khi gold có ít nhất một nhãn của lớp đó. LVL-FID-002_20261011_PROJECT_CLASS.md

Một nhãn chỉ chứng minh rằng lớp đã có annotation; nó không chứng minh gold set đã được chuẩn bị đầy đủ để đánh giá chất lượng.
Đề xuất: thay điều kiện này bằng việc xác nhận gold set của lớp đã được đăng ký, kiểm tra hợp lệ và đánh dấu sẵn sàng theo quy tắc của FID-003. Không tự đặt số ảnh tối thiểu trong FID-002 khi tiêu chí đó chưa được quyết định.



P0-3
Cơ chế cô lập dữ liệu cần chống cả đường dẫn gián tiếp
Tài liệu chặn .., đường dẫn tuyệt đối nằm ngoài data_root, và yêu cầu kiểm thử hai dự án không đọc chéo. LVL-FID-002_20261011_PROJECT_CLASS.md

Kiểm tra chuỗi đường dẫn đơn thuần chưa đủ. Đường dẫn có thể đi ra ngoài thư mục thông qua symbolic link/junction hoặc qua cache và tệp đầu ra được cấu hình ở nơi khác.
Đề xuất: chuẩn hóa đường dẫn thực trước khi đọc/ghi, kiểm tra nó vẫn nằm trong vùng cho phép; áp dụng cùng nguyên tắc cho ảnh, nhãn, gold, prediction, model/checkpoint, cache và báo cáo. Thêm test trên Windows cho đường dẫn ổ đĩa, UNC và junction/symlink nếu môi trường hỗ trợ.



P0-4
Chưa có quy tắc khi định nghĩa lớp thay đổi
Q2 hiện đề xuất lớp mới phải dùng tên mới và lớp cũ đóng băng. Đây là đề xuất, chưa phải yêu cầu đã xác nhận. LVL-FID-002_20261011_PROJECT_CLASS.md

Rủi ro: tên lớp không phải định danh đủ bền. Người dùng có thể đổi prompt hoặc định nghĩa lớp mà hệ thống vẫn giữ kết quả chấm cũ như thể đó là cùng một cấu hình.
Đề xuất: mỗi lớp có một class_id ổn định và một phiên bản định nghĩa. Khi thay đổi trường ảnh hưởng đến ý nghĩa lớp, tạo phiên bản mới và xác định rõ bằng chứng, kết quả đánh giá hoặc quyết định nào cần chạy lại. Không âm thầm ghi đè lịch sử cũ.



P1 — Nên giải quyết ngay trong bản sửa kế tiếp
Vấn đề	Vì sao cần sửa	Hướng đề xuất
independence_unit	Tài liệu ghi nếu thiếu thì mặc định nhóm theo video/lượt chụp. Nhưng cách nhóm này có thể không đúng với dữ liệu thực tế.	Không tự động coi video hoặc capture session là đúng cho mọi dự án. Xác định đây là tên trường trong manifest, cách ánh xạ dữ liệu, và cách xử lý khi thiếu.
prompts có nhiều câu nhưng chỉ dùng câu đầu	Cấu hình tạo cảm giác có nhiều prompt được sử dụng, trong khi thực tế chỉ một prompt tham gia zero-shot.	Hoặc giới hạn một prompt trong phiên bản đầu, hoặc quy định cách chạy nhiều prompt, hợp nhất kết quả và ghi nhận prompt đã dùng. Không chọn prompt dựa trên gold test cuối cùng.
anchors: [] chưa có định nghĩa vận hành	Chưa rõ anchors là ảnh mẫu, hộp mẫu, điểm mẫu hay tập ví dụ; tài liệu ghi chúng chưa dùng ở zero-shot.	Giữ trường này ở mức khai báo và chưa cho nó ảnh hưởng kết quả cho đến khi có định nghĩa được xác nhận.
classes_state.json có thể bị sửa tay	Rủi ro mất lịch sử, trạng thái không nhất quán hoặc bằng chứng bị thay thế.	Thêm lịch sử chuyển trạng thái append-only, ghi thời điểm, người thao tác, trạng thái trước/sau, lý do và mã/hash bằng chứng.
Thêm lớp mới có thể ảnh hưởng dữ liệu lớp cũ	T3 chỉ kiểm tra trạng thái lớp cũ không đổi.	Kiểm tra cả class_id, phiên bản cấu hình, lịch sử chuyển trạng thái và các tham chiếu đến gold/model/evaluation hiện có.
Kiểm tra hợp lệ bị trùng giữa FID-001 và FID-002	FID-002 nói project.validate đã có và sẽ được mở rộng.	Xác định một nơi triển khai kiểm tra chính; FID-002 mở rộng hợp đồng chứ không tạo một validator độc lập có thể lệch hành vi.
LVL-FID-002_20261011_PROJECT_CLASS.md

4. Thiết kế trạng thái lớp nên được làm rõ như thế nào?
Tôi không khuyến nghị thêm nhiều trạng thái chỉ để làm tài liệu trông đầy đủ. Điều quan trọng là mỗi trạng thái có một ý nghĩa duy nhất và điều kiện chuyển tiếp có thể kiểm tra được.
Trước hết cần phân biệt hai lớp khái niệm:
- Trạng thái cold start: lớp đã khai báo, gold đã sẵn sàng, draft đã tạo, đã chấm và có quyết định YES/NO.
- Trạng thái vận hành: lớp đang trong vòng Stage 1, đã đủ điều kiện chuyển sang Stage 2, đang huấn luyện hoặc đã có model được chấp nhận.
FID-002 hiện đặt cả hai loại vào cùng một chuỗi. Điều đó có thể dùng được, nhưng phải định nghĩa rõ STAGE1_WITH_DRAFTS và STAGE1_FROM_SCRATCH là trạng thái bắt đầu Stage 1 hay trạng thái của cả giai đoạn Stage 1.
Ma trận chuyển trạng thái đề xuất
Đây là đề xuất thiết kế cần xác nhận, không phải nội dung đã được phê duyệt trong FID.
Trạng thái hiện tại	Chuyển sang	Điều kiện tối thiểu nên kiểm tra
Chưa khai báo	DEFINED	Cấu hình dự án và định nghĩa lớp hợp lệ; có định danh lớp.
DEFINED	GOLD_READY	FID-003 xác nhận gold set của lớp hợp lệ và đã sẵn sàng.
GOLD_READY	DRAFTED	Có prediction/draft được tạo cho đúng dự án, lớp, phiên bản cấu hình và tập ảnh quy định.
DRAFTED	SCORED	Có kết quả chấm của FID-005, liên kết được với draft và cấu hình đã dùng.
SCORED	STAGE1_WITH_DRAFTS	Có quyết định YES của người có thẩm quyền, kèm bằng chứng đánh giá.
SCORED	STAGE1_FROM_SCRATCH	Có quyết định NO của người có thẩm quyền, kèm bằng chứng đánh giá.
Trạng thái Stage 1	STAGE2	FID-006/007 xác nhận các điều kiện chuyển giai đoạn đã được đáp ứng và lưu bằng chứng.
Lưu ý: hàng đầu tiên là mô tả logic, không nhất thiết phải thêm trạng thái UNDEFINED vào tệp JSON.
Quy tắc quan trọng: FID-002 chỉ nên kiểm tra rằng bằng chứng hợp lệ, đúng lớp và đúng phiên bản; không nên tự định nghĩa lại thuật toán chấm của FID-005 hoặc ngưỡng đủ dữ liệu huấn luyện thuộc FID-006/007.
Ngoài ra, nên có danh sách chuyển trạng thái được phép rõ ràng. Ví dụ, không được nhảy trực tiếp từ DEFINED sang SCORED, hoặc từ SCORED sang STAGE2 mà bỏ qua quyết định YES/NO.
5. project.yaml: cần xác định rõ hợp đồng dữ liệu
Cấu trúc trong FID-002 hiện tại:
project: <mã dự án>
data_root: projects/<mã>/data
independence_unit: <trường đơn vị>
classes:
  - name: <tên lớp>
    type: box
    prompts: ["<câu mô tả>"]
    anchors: []
    added: YYYY-MM-DD


Cấu trúc này dễ hiểu, nhưng có một số điểm nên làm rõ trước khi chốt schema. LVL-FID-002_20261011_PROJECT_CLASS.md

5.1. Phân biệt tên hiển thị và định danh
Tên lớp có thể chứa dấu tiếng Việt, khoảng trắng hoặc được đổi tên sau này. Không nên dùng trực tiếp tên hiển thị để tạo đường dẫn thư mục hay làm khóa liên kết giữa các tệp.
Tôi đề xuất phân biệt:
- project_id: định danh dự án, duy nhất và ổn định.
- class_id: định danh lớp, duy nhất trong dự án và không phụ thuộc tên hiển thị.
- name: tên lớp hiển thị cho người dùng.
- definition_version: phiên bản định nghĩa lớp.
- created_at: thời điểm khai báo do hệ thống ghi nhận.
Ví dụ minh họa về cấu trúc dữ liệu, chưa phải schema chốt:
project_id: hydro_inspection_001
schema_version: 1

data_root: projects/hydro_inspection_001/data

classes:
  - class_id: bent_strand
    name: Sợi cáp bị cong
    definition_version: 1
    type: box
    prompts:
      - "A bent strand in the cable"
    anchors: []


Đây chỉ là ví dụ về cách tách định danh khỏi tên hiển thị. Chưa nên tự quyết định rằng definition_version hay cách đặt project_id như trên là bắt buộc nếu nhóm chưa thống nhất.
5.2. added có nên do người dùng nhập?
Tài liệu hiện quy định added: YYYY-MM-DD để thể hiện các lớp được thêm vào ở những thời điểm khác nhau. LVL-FID-002_20261011_PROJECT_CLASS.md

Tôi nghiêng về việc để hệ thống ghi created_at tự động. Lý do:
- Tránh ngày nhập tay không chính xác.
- Phân biệt ngày khai báo với ngày lớp bắt đầu xử lý.
- Có thể đối chiếu lịch sử khi điều tra sự cố.
- Không làm thay đổi ngày tạo lớp khi sửa các trường khác.
Nếu cần nhập lại một dự án cũ, nên phân biệt ngày khai báo trong hệ thống với ngày thực tế của dữ liệu được nhập.
5.3. independence_unit cần được định nghĩa chính xác
Đây là điểm liên quan trực tiếp đến FID-001: đơn vị độc lập ảnh hưởng đến việc đánh giá và bootstrap. FID-002 hiện cho phép thiếu trường này và dùng mặc định theo nhóm video/lượt chụp. LVL-FID-002_20261011_PROJECT_CLASS.md

Cần trả lời ba câu hỏi:
1. Đây là tên trường trong metadata của từng ảnh hay là giá trị định danh một nhóm dữ liệu?
2. Nếu một dự án có nhiều video hoặc nhiều lượt chụp, mỗi ảnh được liên kết với đơn vị độc lập bằng quy tắc nào?
3. Nếu không xác định được đơn vị độc lập, hệ thống có được phép tiếp tục chấm và công bố kết quả hay chỉ được chạy thử nghiệm?
Khuyến nghị của tôi là không tự động gán một đơn vị độc lập giả định khi không có căn cứ. FID-002 có thể cho phép khai báo dự án, nhưng cần cảnh báo hoặc chặn bước đánh giá yêu cầu đơn vị độc lập nếu metadata còn thiếu.

6. Cô lập dữ liệu: không chỉ là đặt dữ liệu đúng thư mục
Đây là một yêu cầu có mức độ quan trọng cao vì LineVue_Label có thể xử lý dữ liệu của nhiều khách hàng. FID-002 quy định dữ liệu ảnh, nhãn, gold và model của dự án A không được đọc khi chạy dự án B. LVL-FID-002_20261011_PROJECT_CLASS.md

Tôi đề xuất thiết kế cơ chế kiểm tra như sau.
Bước 1 — Xác định project context

Mỗi tác vụ phải biết project_id và đường dẫn gốc hợp lệ của dự án trước khi truy cập dữ liệu.


Bước 2 — Kiểm tra mọi đường dẫn

Phân giải đường dẫn và xác nhận đích thực tế nằm trong vùng được phép. Không chỉ tìm chuỗi .. trong tên đường dẫn.


Bước 3 — Ràng buộc các artifact với dự án

Prediction, annotation, gold, checkpoint, cache và kết quả đánh giá phải có thông tin xác định dự án, lớp và phiên bản cấu hình tương ứng.

Bước 4 — Kiểm thử đường truy cập thực tế

Tạo hai dự án giả A và B, đưa dữ liệu đánh dấu riêng vào mỗi dự án, sau đó xác minh B không thể đọc artifact của A qua các đường truy cập được hỗ trợ.

Các ca kiểm thử cần bổ sung
- Đường dẫn tương đối hợp lệ bên trong data_root.
- Đường dẫn có .. thoát khỏi thư mục dự án.
- Đường dẫn tuyệt đối nằm ngoài thư mục dự án.
- Đường dẫn thông qua symlink/junction trỏ ra ngoài thư mục dự án.
- Cache của dự án A bị tham chiếu nhầm khi chạy dự án B.
- Model/checkpoint của A bị cấu hình làm đầu vào cho B.
- Tệp cấu hình B trỏ đến gold set của A.
- Tên dự án chứa ký tự không hợp lệ hoặc có nguy cơ làm thay đổi đường dẫn.
- Hai tiến trình cùng cập nhật trạng thái dự án.
Một điểm cần phân biệt: việc lưu dữ liệu ngoài Git giúp tránh đưa dữ liệu khách hàng vào repository, nhưng không tự nó đảm bảo tính bảo mật. Cần kiểm tra thêm các đường ghi, cache, log và tệp xuất. FID-002 không nhất thiết phải triển khai toàn bộ cơ chế phân quyền doanh nghiệp, nhưng phải tạo ranh giới dữ liệu đáng tin cậy cho các FID sau.

7. classes_state.json: nên có lịch sử, không chỉ trạng thái hiện tại
FID-002 đề xuất mỗi lớp lưu trạng thái, ngày chuyển, người chuyển và mã bằng chứng. Tài liệu cũng nêu rủi ro tệp JSON bị sửa tay và đề xuất lịch sử append-only cùng hash bằng chứng. LVL-FID-002_20261011_PROJECT_CLASS.md

Tôi đồng ý với hướng này. Nên làm rõ hai phần:
- Current state: trạng thái hiện tại, dùng để điều khiển pipeline.
- Transition history: các sự kiện chuyển trạng thái, dùng để kiểm toán và truy nguyên.
Ví dụ minh họa cho một sự kiện lịch sử:
{
  "class_id": "bent_strand",
  "from_state": "DRAFTED",
  "to_state": "SCORED",
  "actor": "andy",
  "timestamp": "2026-10-11T18:30:00Z",
  "evidence_id": "EXP-001",
  "reason": "Scoring completed",
  "config_hash": "<hash>",
  "schema_version": 1
}


Đây là ví dụ về trường dữ liệu, không phải yêu cầu bắt buộc đã có trong FID.
Các nguyên tắc triển khai tôi khuyến nghị
1. Mọi thay đổi trạng thái đi qua một hàm duy nhất, không cho các FID khác tự sửa trực tiếp trạng thái.
2. Kiểm tra chuyển tiếp hợp lệ trước khi ghi.
3. Ghi lịch sử và cập nhật trạng thái hiện tại theo cách tránh trạng thái cập nhật một nửa khi chương trình lỗi.
4. Khi khởi động, kiểm tra schema và phát hiện JSON hỏng hoặc dữ liệu trạng thái không nhất quán.
5. Không cho một lần chạy cũ ghi đè trạng thái mới nếu có hai tiến trình cập nhật đồng thời.
6. Bằng chứng phải tham chiếu được đến tệp hoặc bản ghi cụ thể; nên có hash để phát hiện nội dung đã thay đổi.
Lưu ý: append-only trong ứng dụng không có nghĩa là bất khả sửa đổi tuyệt đối. Nếu cần bảo đảm kiểm toán mạnh hơn, có thể bổ sung quyền truy cập tệp và lưu lịch sử ở nơi riêng. Đây là phần có thể để ngoài phạm vi Phase 1 nếu hệ thống hiện chỉ phục vụ một người dùng.

8. Đánh giá các tiêu chí nghiệm thu T1–T5
FID-002 hiện có năm nhóm tiêu chí: kiểm tra cấu hình, vòng trạng thái, thêm lớp mới, cô lập dữ liệu và tổng quát hóa cho dự án có 1 hoặc 5 lớp. LVL-FID-002_20261011_PROJECT_CLASS.md

Test	Đánh giá	Điều cần bổ sung
T1 — Validation	Đúng hướng	Kiểm tra schema, kiểu dữ liệu, project_id, class_id, prompt rỗng, trường bắt buộc, đường dẫn không hợp lệ và independence_unit thiếu.
T2 — State machine	Quan trọng nhất	Kiểm thử từng chuyển tiếp hợp lệ và không hợp lệ; thiếu bằng chứng, sai lớp, sai phiên bản cấu hình, người quyết định YES/NO bị thiếu.
T3 — Thêm lớp	Chưa đủ	Ngoài trạng thái, phải kiểm tra định danh, cấu hình, lịch sử và các artifact của lớp cũ không đổi.
T4 — Isolation	Phải mở rộng	Thử đường dẫn gián tiếp, symlink/junction, cache và checkpoint, không chỉ .. hoặc đường dẫn tuyệt đối.
T5 — Generality	Hợp lý nhưng còn hẹp	Thêm kiểm thử tên có dấu, khoảng trắng, ký tự Unicode, tên trùng sau chuẩn hóa và các trường hợp dữ liệu thiếu.
Tôi đề nghị thêm T6 và T7
T6 — Tính toàn vẹn của trạng thái
- JSON bị hỏng không khiến hệ thống âm thầm chuyển lớp về trạng thái mặc định.
- Không thể nhảy trạng thái bằng cách sửa một trường riêng lẻ.
- Khi thao tác thất bại, trạng thái cũ và lịch sử vẫn nhất quán.
- Thao tác lặp lại không tạo ra chuyển trạng thái mâu thuẫn.
T7 — Phiên bản định nghĩa và bằng chứng
- Đổi tên hiển thị không làm mất định danh lớp.
- Thay đổi prompt hoặc định nghĩa có thể được truy vết.
- Kết quả chấm của phiên bản cũ không bị nhận nhầm là kết quả của phiên bản mới.
- Thêm lớp mới không làm thay đổi cấu hình và artifact của lớp hiện hữu.
Đây là các đề xuất mở rộng bộ test; chúng cần được đưa vào FID sau khi Andy chấp thuận phạm vi.

9. Những câu hỏi cần Andy chốt
FID-002 hiện nêu Q1 về Type, anchors, prompts và Q2 về việc lớp có thể quay lại cold start hay không. LVL-FID-002_20261011_PROJECT_CLASS.md

Tôi đề nghị chốt theo thứ tự sau:
Các lựa chọn dưới đây là khuyến nghị để Andy quyết định; chưa có lựa chọn nào được coi là phê duyệt.
Q1 — Ý nghĩa của Type, anchors, prompts

Giữ giả định box/point, chờ xác nhận của James

Chốt box/point ngay trong LVL-FID-002


Q2 — Khi định nghĩa một lớp thay đổi

Giữ class_id, tạo phiên bản định nghĩa mới và truy vết bằng chứng

Bắt buộc tạo class_id mới cho mọi thay đổi


Q3 — Thiếu independence_unit

Không tự mặc định; cảnh báo hoặc chặn đánh giá cần đơn vị độc lập

Mặc định group theo video/lượt chụp


Q4 — Cách tổ chức trạng thái

Giữ chuỗi hiện tại, làm rõ điều kiện chuyển tiếp

Tách cold start và trạng thái Stage 1/Stage 2


Q5 — Ghi trạng thái

Current state + transition history, ghi an toàn

Chỉ dùng JSON trạng thái đơn giản trong Phase 1


Gửi lựa chọn để tiếp tục
10. Thứ tự sửa FID-002 trước khi code
1. Sửa state machine: định nghĩa điều kiện cho DRAFTED, SCORED, YES/NO và chuyển sang Stage 2; thống nhất ranh giới trách nhiệm với FID-003, 005, 006 và 007.
2. Sửa quy tắc GOLD_READY: dùng xác nhận sẵn sàng của FID-003, không chỉ đếm số nhãn.
3. Chốt ranh giới dữ liệu: quy tắc phân giải đường dẫn, chống truy cập chéo, cách xử lý symlink/junction và phạm vi artifact.
4. Thiết kế định danh và versioning: tách tên hiển thị khỏi ID, quy định thay đổi định nghĩa lớp và hiệu lực của kết quả đánh giá cũ.
5. Nâng cấp trạng thái và bằng chứng: ghi lịch sử chuyển tiếp, kiểm tra tính nhất quán và tránh ghi trạng thái không an toàn.
6. Cập nhật T1–T7: viết test trước khi code để biến các quyết định thành tiêu chí có thể nghiệm thu.
Kết luận cuối cùng
FID-002 là một FID có vai trò nền tảng, không chỉ là tệp cấu hình. Nó định nghĩa danh tính của dự án, vòng đời của từng lớp và ranh giới dữ liệu mà các FID về gold set, VLM, scoring, SAM 3 và huấn luyện sẽ dựa vào.
Tôi khuyến nghị chưa code theo nguyên trạng v0.1. Ưu tiên cao nhất là làm rõ state machine, tiêu chuẩn GOLD_READY, cơ chế cô lập dữ liệu và cách xử lý thay đổi định nghĩa lớp. Các nội dung này ảnh hưởng đến tính đúng đắn của toàn bộ pipeline, không đơn thuần là chi tiết triển khai.
Sau khi chỉnh sửa, FID-002 nên có một hợp đồng rõ ràng: mỗi lớp có định danh ổn định, trạng thái hợp lệ, bằng chứng truy nguyên được, và chỉ được truy cập dữ liệu thuộc đúng dự án.