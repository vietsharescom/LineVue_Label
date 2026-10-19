1. Thiếu trạng thái CLASS_DISCOVERY

Đây là lỗ hổng lớn nhất hiện nay.

Sau các FID mới:

Plain Text
015
016

đã xuất hiện:

Plain Text
Ontology
Class Card
Anchors

Nhưng pipeline trạng thái hiện tại là:

Plain Text
init
↓
gold

Trong thực tế LineVue sẽ là:

Plain Text
Detect anomaly
↓
Cluster
↓
Class Discovery
↓
Class Card
↓
init
``

Hiện FID-008 chưa có.

Mình sẽ thêm:

Plain Text
DISCOVERY
↓
CLASS_CARD_DRAFT
↓
CLASS_CARD_APPROVED
↓
DEFINED

trước bước init.

2. Thiếu khái niệm Phenomenon

Sau các thảo luận gần đây:

Plain Text
Phenomenon
!=
Class

Ví dụ:

Plain Text
brown residue

là phenomenon.

Khách quyết:

Plain Text
Deposit

mới là class.

FID-008 hiện đang giả định:

Plain Text
Class đã tồn tại.

Với khách mới điều này thường không đúng.

3. Thiếu event cho taxonomy

Hiện có:

Plain Text
record_keep()

Nhưng nên có thêm:

Plain Text
class_card_created
class_card_approved
class_card_renamed
alias_added
ontology_updated

Nếu không:

Plain Text
Deposit

đổi thành:

Plain Text
Contamination

không trace được.

Điều mình thích nhất
status

Đây là phần giá trị nhất.

Ví dụ:

Plain Text
python -m lvl.pipeline status
 

in:

Plain Text
deposit
STATE = STAGE1_WITH_DRAFTS
 
NEXT:
batch
 
ACTION:
Andy approve batch

Thực ra đây chính là:

Plain Text
Project Manager của hệ thống

Và là thứ hiện tại nhóm đang thiếu.

Liên hệ với FID-015/FID-016

Sau các thảo luận về:

Plain Text
Class Card
Ontology
Prompt
Anchors
``

Mình sẽ sửa sơ đồ:

Plain Text
Discovery
↓
Class Card
↓
FID-008
↓
Gold
↓
Cold Start
↓
Stage 1
↓
Stage 2

Nếu không:

Plain Text
Class Card

đang xuất hiện như từ trên trời rơi xuống.

Kết luận

Theo mình:

FID-008

không phải FID triển khai model.

Nó là:

Plain Text
Operating System

của toàn bộ LineVue.

Đánh giá:

Plain Text
Kiến trúc hiện tại : 8.5/10

Để tương thích với FID-015/FID-016 mới, mình khuyên bổ sung thêm:

Plain Text
DISCOVERY
CLASS_CARD_DRAFT
CLASS_CARD_APPROVED
ONTOLOGY_EVENT

trước DEFINED.

Khi làm vậy, FID-008 sẽ thực sự trở thành FID kết nối toàn bộ:

Plain Text
Ontology
↓
Class Card
↓
Stage 0
↓
Stage 1
↓
Stage 2
↓
Deploy

thành một pipeline xuyên suốt thay vì chỉ nối các module kỹ thuật hiện có.