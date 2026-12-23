se si spr ts=2 sw=2 nu scs is hls mouse=a cb=unnamedplus
syn on

" Select lines, then :Hash
ca Hash w !cpp -dD -P -fpreprocessed\|tr -d '[:space:]'
	\\|(md5sum 2>/dev/null\|\|md5 -q)\|cut -c-6
